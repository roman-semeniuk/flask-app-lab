from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SelectField, SubmitField
from wtforms.validators import DataRequired, Length, Email, Regexp


class ContactForm(FlaskForm):
    name = StringField("Ім'я", validators=[
        DataRequired(message="Поле є обов'язковим"),
        Length(min=4, max=10, message="Довжина імені повинна бути від 4 до 10 символів")
    ])
    email = StringField("Електронна пошта", validators=[
        DataRequired(message="Поле є обов'язковим"),
        Email(message="Некоректний формат електронної пошти")
    ])
    phone = StringField("Телефон", validators=[
        DataRequired(message="Поле є обов'язковим"),
        Regexp(r"^\+380\d{9}$", message="Формат телефону: +380XXXXXXXXX")
    ])
    subject = SelectField("Тема", choices=[
        ("", "Оберіть тему..."),
        ("general", "Загальне питання"),
        ("support", "Технічна підтримка"),
        ("collaboration", "Співпраця")
    ], validators=[
        DataRequired(message="Оберіть тему повідомлення")
    ])
    message = TextAreaField("Повідомлення", validators=[
        DataRequired(message="Поле є обов'язковим"),
        Length(max=500, message="Довжина повідомлення не повинна перевищувати 500 символів")
    ])
    submit = SubmitField("Надіслати")
