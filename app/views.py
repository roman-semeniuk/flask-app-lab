import logging
from pathlib import Path
from flask import request, redirect, url_for, render_template, flash
from .forms import ContactForm

log_dir = Path("logs")
log_dir.mkdir(exist_ok=True)

contact_logger = logging.getLogger("contact_logger")
if not contact_logger.handlers:
    file_handler = logging.FileHandler(log_dir / "contacts.log", encoding="utf-8")
    formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")
    file_handler.setFormatter(formatter)
    contact_logger.addHandler(file_handler)
    contact_logger.setLevel(logging.INFO)


def init_routes(app):
    @app.route("/")
    def main():
        return redirect(url_for("home"))

    @app.route("/homepage")
    def home():
        agent = request.user_agent
        return render_template("homepage.html", title="Головна", agent=agent)

    @app.route("/resume")
    def resume():
        return render_template("resume.html", title="Резюме")

    @app.route("/contacts", methods=["GET", "POST"])
    def contacts():
        form = ContactForm()
        if form.validate_on_submit():
            contact_logger.info(
                f"Ім'я: {form.name.data} | Email: {form.email.data} | Телефон: {form.phone.data} | "
                f"Тема: {form.subject.data} | Повідомлення: {form.message.data}"
            )
            flash("Ваше повідомлення успішно надіслано та збережено!", "success")
            return redirect(url_for("contacts"))

        if request.method == "POST":
            flash("Помилка при заповненні форми. Перевірте введені дані.", "danger")

        return render_template("contacts.html", title="Контакти", form=form)
