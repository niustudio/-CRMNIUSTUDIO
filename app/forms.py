from datetime import date
from flask_wtf import FlaskForm
from wtforms import DateField, FloatField, SelectField, StringField, SubmitField
from wtforms.validators import DataRequired, Length, NumberRange, Optional


class ClientForm(FlaskForm):
    nombre = StringField("Nombre", validators=[DataRequired(), Length(max=120)])
    cif = StringField("CIF", validators=[DataRequired(), Length(max=30)])
    direccion = StringField("Dirección", validators=[DataRequired(), Length(max=255)])
    submit = SubmitField("Guardar cliente")


class ProviderForm(FlaskForm):
    nombre = StringField("Nombre", validators=[DataRequired(), Length(max=120)])
    cif = StringField("CIF", validators=[DataRequired(), Length(max=30)])
    direccion = StringField("Dirección", validators=[DataRequired(), Length(max=255)])
    submit = SubmitField("Guardar proveedor")


class InvoiceForm(FlaskForm):
    fecha = DateField("Fecha", validators=[DataRequired()], default=date.today)
    tipo = SelectField(
        "Tipo de factura",
        choices=[("ingreso", "Ingreso (cliente)"), ("gasto", "Gasto (proveedor)")],
        validators=[DataRequired()],
    )
    party_id = SelectField("Cliente/Proveedor", coerce=int, validators=[Optional()])
    concepto = StringField("Concepto", validators=[DataRequired(), Length(max=255)])
    subtotal = FloatField("Subtotal", validators=[DataRequired(), NumberRange(min=0)])
    iva = FloatField("IVA", validators=[DataRequired(), NumberRange(min=0)])
    retencion = FloatField("Retención", validators=[DataRequired(), NumberRange(min=0)])
    submit = SubmitField("Guardar factura")


class InvoiceFilterForm(FlaskForm):
    year = SelectField("Año", coerce=int, validators=[Optional()])
    month = SelectField("Mes", coerce=int, validators=[Optional()])
    quarter = SelectField("Trimestre", coerce=int, validators=[Optional()])
    tipo = SelectField(
        "Tipo",
        choices=[(0, "Todos"), (1, "Ingreso"), (2, "Gasto")],
        coerce=int,
        validators=[Optional()],
    )
    submit = SubmitField("Aplicar filtros")
