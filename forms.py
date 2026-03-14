from flask_wtf import FlaskForm
from wtforms import StringField, IntegerField, RadioField, SelectMultipleField
from wtforms.validators import DataRequired, Length, NumberRange
from wtforms.widgets import ListWidget, CheckboxInput
from wtforms import StringField, IntegerField, RadioField, SelectMultipleField, DateField

class PizzaForm(FlaskForm):

    nombre = StringField(
        'Nombre',
        validators=[
            DataRequired(message='El nombre es requerido'),
            Length(min=3, max=50, message='El nombre debe tener entre 3 y 50 caracteres')
        ]
    )

    direccion = StringField(
        'Dirección',
        validators=[
            DataRequired(message='La dirección es requerida'),
            Length(min=5, max=100, message='Ingrese una dirección válida')
        ]
    )

    telefono = StringField(
        'Teléfono',
        validators=[
            DataRequired(message='El teléfono es requerido'),
            Length(min=8, max=15, message='Ingrese un teléfono válido')
        ]
    )

    tamano = RadioField(
        'Tamaño Pizza',
        choices=[
            ('chica', 'Chica $40'),
            ('mediana', 'Mediana $80'),
            ('grande', 'Grande $120')
        ],
        validators=[DataRequired(message='Seleccione un tamaño de pizza')]
    )

    ingredientes = SelectMultipleField(
        'Ingredientes',
        choices=[
            ('jamon', 'Jamón $10'),
            ('pina', 'Piña $10'),
            ('champinones', 'Champiñones $10')
        ],
        option_widget=CheckboxInput(),
        widget=ListWidget(prefix_label=False)
    )

    num_pizzas = IntegerField(
        'Num. de Pizzas',
        validators=[
            DataRequired(message='Ingrese el número de pizzas'),
            NumberRange(min=1, message='Debe pedir al menos una pizza')
        ]
    )

    fecha_compra = DateField(
    'Fecha de compra',
    format='%Y-%m-%d',
    validators=[DataRequired(message='La fecha es requerida')]
)