from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import StringField, TextAreaField, SubmitField, DecimalField, SelectField, IntegerField
from wtforms.validators import DataRequired, Length, NumberRange
from ..utils.repo import CATEGORIES


class ProductForm(FlaskForm):
    name = StringField("Назва товару", validators=[
        DataRequired(message="Вкажіть назву товару"),
        Length(min=3, message="Назва повинна містити мінімум 3 символи")
    ])
    content = TextAreaField(
        "Опис товару",
        render_kw={"rows": 5, "cols": 40},
        validators=[DataRequired(message="Вкажіть опис товару")]
    )
    price = DecimalField(
        "Ціна",
        places=2,
        rounding=None,
        validators=[
            DataRequired(message="Вкажіть ціну"),
            NumberRange(min=0.01, message="Ціна повинна бути додатним числом")
        ]
    )
    category = SelectField(
        "Категорія",
        choices=[(c, c) for c in CATEGORIES],
        validators=[DataRequired(message="Оберіть категорію")]
    )
    quantity = IntegerField(
        "Кількість на складі",
        validators=[
            DataRequired(message="Вкажіть кількість"),
            NumberRange(min=0, message="Кількість не може бути від'ємною")
        ]
    )
    image = FileField(
        "Зображення товару",
        validators=[
            FileAllowed(["png", "jpg", "jpeg"], "Дозволені лише формати PNG, JPG або JPEG")
        ]
    )
    submit = SubmitField("Додати товар")


PostForm = ProductForm
