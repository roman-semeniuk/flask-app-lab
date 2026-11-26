import uuid
from pathlib import Path
from werkzeug.utils import secure_filename
from flask import render_template, abort, flash, redirect, url_for, request
from . import products_bp
from ..utils.repo import product_repo
from .forms import ProductForm


def save_image(file_data):
    if not file_data or not getattr(file_data, "filename", None):
        return ""
    filename = secure_filename(file_data.filename)
    if not filename:
        return ""
    ext = Path(filename).suffix.lower()
    unique_name = f"{uuid.uuid4().hex}{ext}"
    upload_dir = Path(__file__).resolve().parent / "static" / "uploads"
    upload_dir.mkdir(parents=True, exist_ok=True)
    file_data.save(upload_dir / unique_name)
    return f"uploads/{unique_name}"


@products_bp.route("/products", endpoint="get_products")
@products_bp.route("/", endpoint="index")
@products_bp.route("")
def get_products():
    products = product_repo.get_all()
    return render_template("products.html", products=products, title="Каталог товарів")


@products_bp.route("/products/<int:id>", endpoint="detail_product")
@products_bp.route("/<int:id>", endpoint="detail")
def detail_product(id):
    product = product_repo.get_by_id(id)
    if product is None:
        abort(404)
    return render_template("detail_product.html", product=product, title=product["name"])


@products_bp.route("/products/new", methods=["GET", "POST"], endpoint="create_product")
@products_bp.route("/products/add", methods=["GET", "POST"])
@products_bp.route("/add", methods=["GET", "POST"])
@products_bp.route("/new", methods=["GET", "POST"])
def create_product():
    form = ProductForm()
    if form.validate_on_submit():
        image_path = save_image(form.image.data)
        product_data = {
            "name": form.name.data,
            "content": form.content.data,
            "price": float(form.price.data),
            "category": form.category.data,
            "quantity": int(form.quantity.data),
            "image": image_path
        }
        product_repo.create(product_data)
        flash("Товар успішно додано!", "success")
        return redirect(url_for(".get_products"))

    if request.method == "POST":
        flash("Помилка при заповненні форми. Перевірте введені дані.", "danger")

    return render_template("create_product.html", form=form, title="Додати товар")


@products_bp.route("/products/<int:id>/edit", methods=["GET", "POST"], endpoint="edit_product")
@products_bp.route("/<int:id>/edit", methods=["GET", "POST"])
def edit_product(id):
    product = product_repo.get_by_id(id)
    if product is None:
        abort(404)

    form = ProductForm(data=product) if request.method == "GET" else ProductForm()
    if form.validate_on_submit():
        image_path = product.get("image", "")
        if form.image.data and getattr(form.image.data, "filename", None):
            image_path = save_image(form.image.data)

        product_data = {
            "name": form.name.data,
            "content": form.content.data,
            "price": float(form.price.data),
            "category": form.category.data,
            "quantity": int(form.quantity.data),
            "image": image_path
        }
        product_repo.update(id, product_data)
        flash("Товар успішно оновлено!", "success")
        return redirect(url_for(".detail_product", id=id))

    if request.method == "POST":
        flash("Помилка при заповненні форми. Перевірте введені дані.", "danger")

    return render_template("edit_product.html", form=form, product=product, title=f"Редагування: {product['name']}")


@products_bp.route("/products/<int:id>/delete", methods=["POST"], endpoint="delete_product")
@products_bp.route("/<int:id>/delete", methods=["POST"])
def delete_product(id):
    product = product_repo.get_by_id(id)
    if product is None:
        abort(404)
    product_repo.delete(id)
    flash("Товар успішно видалено!", "success")
    return redirect(url_for(".get_products"))
