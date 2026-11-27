from datetime import datetime
from flask_wtf import FlaskForm
from wtforms import BooleanField, DateTimeLocalField, SelectField, StringField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Length, Optional

CATEGORIES = [
    ("news", "Новини"),
    ("publication", "Публікація"),
    ("tech", "Технології"),
    ("other", "Інше"),
]


class PostForm(FlaskForm):
    title = StringField(
        "Заголовок",
        validators=[
            DataRequired(message="Вкажіть заголовок поста"),
            Length(min=2, max=150, message="Заголовок повинен містити від 2 до 150 символів"),
        ],
    )
    content = TextAreaField(
        "Текст поста",
        render_kw={"rows": 5, "cols": 40},
        validators=[DataRequired(message="Вкажіть текст поста")],
    )
    is_active = BooleanField("Активний пост", default=True)
    publish_date = DateTimeLocalField(
        "Дата публікації",
        format="%Y-%m-%dT%H:%M",
        default=datetime.now,
        validators=[Optional()],
    )
    category = SelectField(
        "Категорія",
        choices=CATEGORIES,
        validators=[DataRequired(message="Оберіть категорію")],
    )
    submit = SubmitField("Зберегти")
