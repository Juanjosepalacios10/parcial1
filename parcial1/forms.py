from __future__ import annotations

from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SelectField, IntegerField, BooleanField
from wtforms.validators import DataRequired, Email, Length, NumberRange, Regexp
from wtforms.fields import DateField, TimeField


class EventForm(FlaskForm):
    title = StringField(
        "Título",
        validators=[DataRequired(), Length(min=3, max=120)],
    )
    description = TextAreaField(
        "Descripción",
        validators=[DataRequired(), Length(min=10, max=2000)],
    )
    date = DateField("Fecha", validators=[DataRequired()])
    time = TimeField("Hora", validators=[DataRequired()])
    location = StringField(
        "Ubicación",
        validators=[DataRequired(), Length(max=140)],
    )
    category = SelectField("Categoría", choices=[], validators=[DataRequired()])
    max_attendees = IntegerField(
        "Cupo máximo",
        default=50,
        validators=[DataRequired(), NumberRange(min=1, max=500)],
    )
    featured = BooleanField("Destacado")


class RegistrationForm(FlaskForm):
    name = StringField(
        "Nombre completo",
        validators=[DataRequired(), Length(min=2, max=120)],
    )
    email = StringField(
        "Correo",
        validators=[
            DataRequired(),
            Email(message="Debes ingresar un correo válido."),
            Length(max=140),
            Regexp(r".+@.+\..+", message="Formato de email no válido."),
        ],
    )