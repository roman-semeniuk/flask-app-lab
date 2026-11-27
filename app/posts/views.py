from datetime import datetime
from flask import flash, redirect, render_template, request, session, url_for
from app import db
from . import post_bp
from .forms import PostForm
from .models import Post


@post_bp.route("", methods=["GET"])
@post_bp.route("/", methods=["GET"])
def all_posts():
    stmt = db.select(Post).where(Post.is_active.is_(True)).order_by(Post.posted.desc())
    posts = db.session.scalars(stmt).all()
    return render_template("posts.html", posts=posts, title="Усі пости")


@post_bp.route("/create", methods=["GET", "POST"])
def create_post():
    form = PostForm()
    if form.validate_on_submit():
        author = session.get("username") or "Anonymous"
        new_post = Post(
            title=form.title.data,
            content=form.content.data,
            is_active=form.is_active.data,
            posted=form.publish_date.data or datetime.now(),
            category=form.category.data,
            author=author,
        )
        db.session.add(new_post)
        db.session.commit()
        flash("Пост успішно додано!", "success")
        return redirect(url_for("posts.all_posts"))

    if request.method == "POST":
        flash("Помилка при заповненні форми. Перевірте введені дані.", "danger")

    return render_template("add_post.html", form=form, title="Створити пост", heading="Створити новий пост")


@post_bp.route("/<int:id>", methods=["GET"])
def detail_post(id):
    post = db.get_or_404(Post, id)
    return render_template("detail_post.html", post=post, title=post.title)


@post_bp.route("/<int:id>/update", methods=["GET", "POST"])
def update_post(id):
    post = db.get_or_404(Post, id)
    form = PostForm(obj=post)
    if request.method == "GET":
        form.publish_date.data = post.posted

    if form.validate_on_submit():
        form.populate_obj(post)
        post.posted = form.publish_date.data or post.posted
        db.session.commit()
        flash("Пост успішно оновлено!", "success")
        return redirect(url_for("posts.detail_post", id=post.id))

    if request.method == "POST":
        flash("Помилка при заповненні форми. Перевірте введені дані.", "danger")

    return render_template("add_post.html", form=form, post=post, title="Редагувати пост", heading="Редагувати пост")


@post_bp.route("/<int:id>/delete", methods=["GET", "POST"])
def delete_post(id):
    post = db.get_or_404(Post, id)
    if request.method == "POST":
        db.session.delete(post)
        db.session.commit()
        flash("Пост успішно видалено!", "success")
        return redirect(url_for("posts.all_posts"))

    return render_template("delete_confirm.html", post=post, title="Підтвердження видалення")
