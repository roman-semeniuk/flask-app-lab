import os
import tempfile
import unittest
from app import app
from app.utils.repo import product_repo


class ProductBlueprintTestCase(unittest.TestCase):

    def setUp(self):
        app.config["TESTING"] = True
        app.config["WTF_CSRF_ENABLED"] = False
        self.temp_db = tempfile.NamedTemporaryFile(delete=False, suffix=".json")
        self.temp_db.close()
        app.config["PRODUCTS_DB_PATH"] = self.temp_db.name
        self.client = app.test_client()

    def tearDown(self):
        product_repo.close()
        if os.path.exists(self.temp_db.name):
            os.remove(self.temp_db.name)

    def test_products_list_page(self):
        response = self.client.get("/product/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("Laptop".encode("utf-8"), response.data)
        self.assertIn("Phone".encode("utf-8"), response.data)
        self.assertIn("PC".encode("utf-8"), response.data)

    def test_product_detail_page(self):
        response = self.client.get("/product/1")
        self.assertEqual(response.status_code, 200)
        self.assertIn("Laptop".encode("utf-8"), response.data)
        self.assertIn("1200.00".encode("utf-8"), response.data)

    def test_product_not_found(self):
        response = self.client.get("/product/999")
        self.assertEqual(response.status_code, 404)

    def test_create_product_page_get(self):
        response = self.client.get("/product/new")
        self.assertEqual(response.status_code, 200)
        self.assertIn("Додати новий товар".encode("utf-8"), response.data)

    def test_create_product_post_invalid(self):
        response = self.client.post("/product/new", data={
            "name": "ab",
            "content": "",
            "price": "-5",
            "quantity": "-1"
        })
        self.assertEqual(response.status_code, 200)
        self.assertIn("Помилка при заповненні".encode("utf-8"), response.data)

    def test_create_product_post_valid(self):
        response = self.client.post("/product/new", data={
            "name": "Клавіатура",
            "content": "Механічна бездротова клавіатура з RGB підсвіткою.",
            "price": "95.50",
            "category": "Аксесуари",
            "quantity": "12"
        })
        self.assertEqual(response.status_code, 302)
        with app.app_context():
            created = product_repo.get_by_id(4)
            self.assertIsNotNone(created)
            self.assertEqual(created["name"], "Клавіатура")
            self.assertEqual(created["price"], 95.50)

    def test_edit_product_page_get(self):
        response = self.client.get("/product/1/edit")
        self.assertEqual(response.status_code, 200)
        self.assertIn("Редагування товару".encode("utf-8"), response.data)
        self.assertIn("Laptop".encode("utf-8"), response.data)

    def test_edit_product_post_valid(self):
        response = self.client.post("/product/1/edit", data={
            "name": "Laptop Gaming Pro",
            "content": "Оновлений потужний ноутбук.",
            "price": "1450.00",
            "category": "Комп'ютери",
            "quantity": "7"
        })
        self.assertEqual(response.status_code, 302)
        with app.app_context():
            updated = product_repo.get_by_id(1)
            self.assertEqual(updated["name"], "Laptop Gaming Pro")
            self.assertEqual(updated["price"], 1450.00)
            self.assertEqual(updated["id"], 1)

    def test_edit_product_not_found(self):
        response = self.client.get("/product/999/edit")
        self.assertEqual(response.status_code, 404)

    def test_delete_product_post(self):
        response = self.client.post("/product/1/delete")
        self.assertEqual(response.status_code, 302)
        with app.app_context():
            deleted = product_repo.get_by_id(1)
            self.assertIsNone(deleted)

    def test_delete_product_not_found(self):
        response = self.client.post("/product/999/delete")
        self.assertEqual(response.status_code, 404)


if __name__ == "__main__":
    unittest.main()
