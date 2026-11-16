from flask import render_template, abort
from . import products_bp
from ..utils.repo import product_repo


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
