from flask import Flask, render_template, request, redirect, url_for, flash
from flask_wtf.csrf import CSRFProtect
from flask_migrate import Migrate
import forms
from models import db, Cliente, Pizza, Pedido, DetallePedido
from decimal import Decimal
from datetime import datetime, date
import calendar

csrf = CSRFProtect()
app = Flask(__name__)
app.config.from_object("config.DevelopmentConfig")

db.init_app(app)
migrate = Migrate(app, db)
csrf.init_app(app)

# -------------------------------
pedidos = []
cliente_actual = {}
# -------------------------------

dias_es = {
    "lunes": "monday", "martes": "tuesday", "miércoles": "wednesday",
    "jueves": "thursday", "viernes": "friday", "sábado": "saturday", "domingo": "sunday"
}

meses_es = {
    "enero":1, "febrero":2, "marzo":3, "abril":4, "mayo":5, "junio":6,
    "julio":7, "agosto":8, "septiembre":9, "octubre":10, "noviembre":11, "diciembre":12
}

# -------------------------------

@app.errorhandler(404)
def page_not_found(e):
    return render_template("404.html"), 404


@app.route("/", methods=['GET','POST'])
@app.route("/index", methods=['GET','POST'])
def index():

    form = forms.PizzaForm(request.form)

    hoy = date.today()
    ventas_del_dia = Pedido.query.filter(Pedido.fecha == hoy).all()

    total_dia_bd = sum([float(v.total) for v in ventas_del_dia])

    ventas_mostrar = []

    for v in ventas_del_dia:
        ventas_mostrar.append({
            "nombre": v.cliente.nombre,
            "direccion": v.cliente.direccion,
            "telefono": v.cliente.telefono,
            "fecha": v.fecha,
            "total": float(v.total)
        })

    if request.method == "POST":

        if "tamano" in request.form and form.validate():

            tamano = form.tamano.data
            ingredientes = form.ingredientes.data
            cantidad = form.num_pizzas.data

            cliente_actual.update({
                "nombre": form.nombre.data,
                "direccion": form.direccion.data,
                "telefono": form.telefono.data,
                "fecha": form.fecha_compra.data
            })

            precio_base = {"chica":40,"mediana":80,"grande":120}[tamano]

            subtotal = (precio_base + len(ingredientes)*10) * cantidad

            pedidos.append({
                "tamano":tamano,
                "ingredientes":", ".join(ingredientes),
                "cantidad":cantidad,
                "subtotal":subtotal
            })

            return redirect(url_for("index"))

    return render_template(
        "index.html",
        form=form,
        pedidos=pedidos,
        ventas=ventas_mostrar,
        total_dia=total_dia_bd
    )


@app.route("/consultas", methods=["GET","POST"])
def consultas():

    form = forms.PizzaForm(request.form)
    resultados_consulta = []

    if request.method == "POST":

        accion = request.form.get("accion")

        if accion == "consultar_dia":

            dia = request.form.get("dia_consulta","").strip().lower()

            dia_python = dias_es.get(dia)

            if dia_python:

                for v in Pedido.query.all():

                    if v.fecha.strftime("%A").lower() == dia_python:

                        resultados_consulta.append({
                            "nombre":v.cliente.nombre,
                            "total":v.total,
                            "fecha":v.fecha,
                            "detalles":v.detalles
                        })

        elif accion == "consultar_mes":

            mes = request.form.get("mes_consulta","").strip().lower()

            mes_num = meses_es.get(mes)

            if mes_num:

                ventas = Pedido.query.filter(db.extract('month',Pedido.fecha)==mes_num).all()

                for v in ventas:

                    resultados_consulta.append({
                        "nombre":v.cliente.nombre,
                        "total":v.total,
                        "fecha":v.fecha,
                        "detalles":v.detalles
                    })

    return render_template(
        "consultas.html",
        form=form,
        resultados_consulta=resultados_consulta
    )


@app.route("/quitar/<int:index>")
def quitar(index):

    if index < len(pedidos):
        pedidos.pop(index)

    return redirect(url_for("index"))


@app.route("/terminar")
def terminar():

    if not pedidos:

        flash("No hay pizzas en el pedido")
        return redirect(url_for("index"))

    cliente = Cliente.query.filter_by(
        nombre=cliente_actual.get("nombre"),
        direccion=cliente_actual.get("direccion"),
        telefono=cliente_actual.get("telefono")
    ).first()

    if not cliente:

        cliente = Cliente(
            nombre=cliente_actual.get("nombre"),
            direccion=cliente_actual.get("direccion"),
            telefono=cliente_actual.get("telefono")
        )

        db.session.add(cliente)
        db.session.commit()

    pedido_obj = Pedido(
        id_cliente=cliente.id_cliente,
        fecha=cliente_actual.get("fecha"),
        total=sum(p["subtotal"] for p in pedidos)
    )

    db.session.add(pedido_obj)
    db.session.commit()

    for p in pedidos:

        pizza = Pizza.query.filter_by(
            tamano=p["tamano"],
            ingredientes=p["ingredientes"]
        ).first()

        if not pizza:

            pizza = Pizza(
                tamano=p["tamano"],
                ingredientes=p["ingredientes"],
                precio=Decimal(p["subtotal"])/p["cantidad"]
            )

            db.session.add(pizza)
            db.session.commit()

        detalle = DetallePedido(
            id_pedido=pedido_obj.id_pedido,
            id_pizza=pizza.id_pizza,
            cantidad=p["cantidad"],
            subtotal=p["subtotal"]
        )

        db.session.add(detalle)

    db.session.commit()

    flash(f"Pedido terminado. Total a pagar: ${pedido_obj.total}")

    pedidos.clear()
    cliente_actual.clear()

    return redirect(url_for("index"))


if __name__ == "__main__":

    csrf.init_app(app)
    app.run(debug=True)