from pathlib import Path
from datetime import datetime
from tinydb import TinyDB, Query
from flask import current_app

DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)
DEFAULT_DB_PATH = DATA_DIR / "products.json"

CATEGORIES = [
    "Електроніка",
    "Комп'ютери",
    "Смартфони",
    "Аудіо",
    "Аксесуари"
]


class ProductRepository:
    def __init__(self, db_path=None):
        self._default_db_path = db_path or DEFAULT_DB_PATH
        self._db_instances = {}

    def _get_db(self):
        try:
            path = str(current_app.config.get("PRODUCTS_DB_PATH", self._default_db_path))
        except RuntimeError:
            path = str(self._default_db_path)
        if path not in self._db_instances:
            self._db_instances[path] = TinyDB(path)
        return self._db_instances[path]

    def _get_table(self):
        db = self._get_db()
        table = db.table("products")
        if len(table) == 0:
            initial_products = [
                {
                    "id": 1,
                    "name": "Laptop",
                    "price": 1200.0,
                    "content": "Потужний ноутбук з процесором Intel Core i7, 16 ГБ оперативної пам’яті та SSD на 512 ГБ.",
                    "category": "Комп'ютери",
                    "quantity": 10,
                    "image": "",
                    "created_at": "2026-11-13 10:00:00"
                },
                {
                    "id": 2,
                    "name": "Phone",
                    "price": 800.0,
                    "content": "Смартфон із 6.5-дюймовим OLED-дисплеєм, подвійною камерою та акумулятором на 5000 мА·год.",
                    "category": "Смартфони",
                    "quantity": 25,
                    "image": "",
                    "created_at": "2026-11-13 10:05:00"
                },
                {
                    "id": 3,
                    "name": "PC",
                    "price": 1800.0,
                    "content": "Настільний комп’ютер для ігор або роботи з графікою: RTX 4070, 32 ГБ RAM, 1 ТБ SSD.",
                    "category": "Комп'ютери",
                    "quantity": 5,
                    "image": "",
                    "created_at": "2026-11-13 10:10:00"
                }
            ]
            table.insert_multiple(initial_products)
        return table

    def get_all(self):
        table = self._get_table()
        return table.all()

    def get_by_id(self, product_id):
        table = self._get_table()
        item = Query()
        result = table.search(item.id == product_id)
        return result[0] if result else None

    def create(self, product_data):
        table = self._get_table()
        all_items = table.all()
        new_id = max(p["id"] for p in all_items) + 1 if all_items else 1
        product_data["id"] = new_id
        if "created_at" not in product_data:
            product_data["created_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        table.insert(product_data)
        return product_data

    def update(self, product_id, product_data):
        table = self._get_table()
        item = Query()
        existing = self.get_by_id(product_id)
        if not existing:
            return None
        product_data["id"] = existing["id"]
        product_data["created_at"] = existing.get("created_at", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        table.update(product_data, item.id == product_id)
        return product_data

    def delete(self, product_id):
        table = self._get_table()
        item = Query()
        return table.remove(item.id == product_id)

    def close(self):
        for db in list(self._db_instances.values()):
            db.close()
        self._db_instances.clear()


product_repo = ProductRepository()
