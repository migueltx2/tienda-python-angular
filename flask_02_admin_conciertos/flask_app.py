# necesario: pip install Flask
# ejemplo basico de uso de flask 
from flask import Flask 
from flask import render_template
from flask import request, redirect, url_for
from flask import jsonify
from datetime import date
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

import re
import os
import logging
import stripe
from dotenv import load_dotenv

import model.repositorio_eventos as repositorio
import model.repositorio_usuarios as repositorio_usuarios

load_dotenv()

app = Flask(__name__) 
STRIPE_API_KEY = os.getenv("STRIPE_API_KEY")
STRIPE_DOMAIN = os.getenv("STRIPE_DOMAIN", "http://localhost:5000").rstrip("/")
CLIENT_URL = os.getenv("CLIENT_URL", "http://localhost:4200").rstrip("/")
# en java seria algo como:
# Flask app = new Flask(rutaArchivoActual);

# --- api REST
@app.route("/rest/obtener-eventos")
def obtener_eventos_rest():
    eventos = repositorio.obtener_eventos_json()
    return jsonify(eventos)

@app.route("/rest/obtener-detalles-evento")
def obtener_detalles_evento():
    id = request.args.get("id")
    evento = repositorio.obtener_evento_por_id(id)
    return jsonify(evento) 


# app.route si no le digo nada mas solo funciona para peticiones tipo get
# app.post es para procesar la peticion por post
@app.post("/rest/registrar-reserva-evento")
def registrar_reserva_evento():
    data = request.get_json()
    error = validar_reserva(data)
    if error:
        return jsonify({"error": error}), 400

    evento = repositorio.obtener_evento_por_id(data["id_evento"])
    if evento is None:
        return jsonify({"error": "El evento seleccionado no existe."}), 400

    try:
        precio = Decimal(str(evento["precio_entrada"]))
        importe_centimos = int(
            (precio * 100).quantize(Decimal("1"), rounding=ROUND_HALF_UP)
        )
    except (InvalidOperation, TypeError, ValueError):
        return jsonify({"error": "El precio del evento no es válido."}), 400

    if importe_centimos < 0:
        return jsonify({"error": "El precio del evento no es válido."}), 400

    if importe_centimos == 0:
        repositorio.registrar_reserva_evento(data)
        return jsonify({"checkout_url": None, "gratis": True})

    if not STRIPE_API_KEY:
        return jsonify({"error": "Stripe no está configurado en el servidor."}), 503

    stripe.api_key = STRIPE_API_KEY
    try:
        checkout = stripe.checkout.Session.create(
            allowed_payment_method_types=["card"],
            line_items=[{
                "price_data": {
                    "currency": "eur",
                    "product_data": {
                        "name": "Entrada - " + (evento.get("ponente") or "Evento"),
                    },
                    "unit_amount": importe_centimos,
                },
                "quantity": 1,
            }],
            mode="payment",
            customer_email=data["reserva"]["email"].strip(),
            success_url=(
                STRIPE_DOMAIN
                + "/stripe/gracias?session_id={CHECKOUT_SESSION_ID}"
            ),
            cancel_url=STRIPE_DOMAIN + "/stripe/repetir",
        )
        repositorio.crear_reserva_pendiente(checkout.id, data)
    except stripe.StripeError:
        logging.exception("No se pudo crear la sesión de pago de Stripe")
        return jsonify({"error": "No se pudo iniciar el pago con Stripe."}), 502

    return jsonify({"checkout_url": checkout.url, "gratis": False})


@app.get("/stripe/gracias")
def pago_confirmado():
    session_id = request.args.get("session_id", "")
    if not session_id or not STRIPE_API_KEY:
        return render_template("pago-cancelado.html", cliente_url=CLIENT_URL), 400

    stripe.api_key = STRIPE_API_KEY
    try:
        checkout = stripe.checkout.Session.retrieve(session_id)
    except stripe.StripeError:
        logging.exception("No se pudo verificar la sesión de pago de Stripe")
        return render_template("pago-cancelado.html", cliente_url=CLIENT_URL), 502

    if checkout.payment_status != "paid":
        return render_template("pago-cancelado.html", cliente_url=CLIENT_URL), 402
    if not repositorio.registrar_reserva_pagada(checkout.id):
        return render_template("pago-cancelado.html", cliente_url=CLIENT_URL), 404

    return render_template("pago-exitoso.html", cliente_url=CLIENT_URL)


@app.get("/stripe/repetir")
def pago_cancelado():
    return render_template("pago-cancelado.html", cliente_url=CLIENT_URL)


def validar_reserva(data):
    if not isinstance(data, dict) or not isinstance(data.get("reserva"), dict):
        return "Los datos de la reserva no son válidos."

    reserva = data["reserva"]
    campos = (
        "nombre", "apellidos", "email", "telefono", "dni",
        "fecha_nacimiento", "direccion", "codigo_postal",
    )
    if any(not isinstance(reserva.get(campo), str) or not reserva[campo].strip() for campo in campos):
        return "Todos los campos de la reserva son obligatorios."

    nombre = reserva["nombre"].strip()
    apellidos = reserva["apellidos"].strip()
    email = reserva["email"].strip()
    telefono = reserva["telefono"].strip()
    dni = reserva["dni"].strip().upper()
    fecha_nacimiento = reserva["fecha_nacimiento"].strip()
    direccion = reserva["direccion"].strip()
    codigo_postal = reserva["codigo_postal"].strip()

    patron_nombre = r"^[A-Za-zÀ-ÿ]+(?:[ '-][A-Za-zÀ-ÿ]+)*$"
    if not re.fullmatch(patron_nombre, nombre) or not 2 <= len(nombre) <= 60:
        return "El nombre debe tener entre 2 y 60 caracteres válidos."
    if not re.fullmatch(patron_nombre, apellidos) or not 2 <= len(apellidos) <= 80:
        return "Los apellidos deben tener entre 2 y 80 caracteres válidos."
    if len(email) > 254 or not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]{2,}", email):
        return "El correo electrónico no es válido."
    if not re.fullmatch(r"\+?[0-9 ()-]+", telefono) or not 9 <= len(re.sub(r"\D", "", telefono)) <= 15:
        return "El teléfono debe contener entre 9 y 15 dígitos."
    if not re.fullmatch(r"(?:[0-9]{8}|[XYZ][0-9]{7})[A-Z]", dni):
        return "El DNI o NIE no tiene un formato válido."
    numero_dni = dni[:-1]
    if dni[0] in "XYZ":
        numero_dni = str("XYZ".index(dni[0])) + dni[1:-1]
    if "TRWAGMYFPDXBNJZSQVHLCKE"[int(numero_dni) % 23] != dni[-1]:
        return "La letra del DNI o NIE no es válida."
    try:
        nacimiento = date.fromisoformat(fecha_nacimiento)
    except ValueError:
        return "La fecha de nacimiento no es válida."
    if not date(1900, 1, 1) <= nacimiento <= date.today():
        return "La fecha de nacimiento debe ser válida y no futura."
    if not 5 <= len(direccion) <= 120:
        return "La dirección debe tener entre 5 y 120 caracteres."
    if not re.fullmatch(r"\d{5}", codigo_postal):
        return "El código postal debe tener 5 cifras."

    try:
        id_evento = int(data.get("id_evento"))
    except (TypeError, ValueError):
        return "El evento seleccionado no es válido."
    if id_evento <= 0:
        return "El evento seleccionado no es válido."

    return None



# -- ruta al a parte publica, la app de angular
@app.route
def inicio():
    return render_template("index.html")


# --- administracion

# vamos a proteger la zona de administracion
ADMIN_PASS = "1234"
# para usar la sesion en flask hay que hacer esto:
app.secret_key = "cualquier valor, lo suyo es una contraseña fuerte"

from functools import wraps 
from flask import session
# esto lo mismo que un interceptor de spring
def validar_admin(f):
    @wraps(f)
    def funcion_decoradora(*args, **kwargs):
        pass_introducido = request.args.get('pass')
        if pass_introducido and pass_introducido == ADMIN_PASS:
            session["admin"] = "ok"

        if not "admin" in session or session["admin"] != "ok":
            return "no puedes pasar!"

        # si la funcion permite ejecutar la funcion destino
        return f(*args,**kwargs)
    return funcion_decoradora

# al igual que en java definiamos rutas que atender
# con @RequestMapping 
@app.route("/admin")
@validar_admin # todas las funciones que tengan esto pueden ser interceptadas por validar_admin
def inicio_admin():
    return render_template("admin.html")

@app.route("/listar-eventos-tech")
def listar_eventos_tech():
    # pedir los eventos tech a la base de datos
    # devolver una vista-un html donde listarlos
    eventos = repositorio.obtener_eventos_tech()
    return render_template("eventos_tech.html", data = eventos)

@app.route("/registrar-evento")
def registrar_evento_tech():
    return render_template("nuevo-evento.html")

@app.route("/guardar-nuevo-evento", methods = ["POST"])
def guardar_nuevo_evento():
    # recibir datos de form y registrarlos en db 
    ponente = request.form.get("ponente", "")
    sala = request.form.get("sala", "")
    sede = request.form.get("sede", "")
    fecha = request.form.get("fecha", "")
    precio_entrada = request.form.get("precio_entrada", "")
    estado = request.form.get("estado", "")
    notas = request.form.get("notas", "")

    # validaciones
    if not re.match( r'^[a-zA-Z0-9\sáéíóúñÁÉÍÓÚÑ\-]{2,50}$', ponente):
        return render_template("nuevo-evento.html", error = "Ponente debe tener entre 2 y 50 caracteres")
    
    precio_entrada = float(precio_entrada) if precio_entrada else None
    fecha = fecha.replace("T", " ")
    id_generada = repositorio.guardar_nuevo_evento(
        ponente, sala, sede, fecha, precio_entrada, estado, notas
    )
    ruta_actual = os.path.dirname(__file__)
    ruta_portada = os.path.join( ruta_actual, "static", "imagenes", str(id_generada) + ".jpg")
    portada = request.files.get("portada") # name del input file
    if not portada:
        return render_template("nuevo-evento.html", error = "Debes elegir una portada")
    portada.save(ruta_portada)

    return redirect(url_for("listar_eventos_tech"))


@app.route("/usuarios")
def listar_usuarios():
    usuarios = repositorio_usuarios.obtener_usuarios()
    return render_template("usuarios.html", data=usuarios)


@app.route("/usuarios/nuevo")
def nuevo_usuario():
    return render_template("usuario-formulario.html")


@app.route("/usuarios/guardar", methods=["POST"])
def guardar_usuario():
    nombre = request.form.get("nombre", "").strip()
    email = request.form.get("email", "").strip()
    rol = request.form.get("rol", "Usuario")
    estado = request.form.get("estado", "Activo")

    if not re.match(r"^[a-zA-ZÀ-ÿ\s]{2,60}$", nombre):
        return render_template(
            "usuario-formulario.html",
            error="El nombre debe tener entre 2 y 60 caracteres.",
            usuario={"nombre": nombre, "email": email, "rol": rol, "estado": estado},
        )
    if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
        return render_template(
            "usuario-formulario.html",
            error="Introduce un correo electrónico válido.",
            usuario={"nombre": nombre, "email": email, "rol": rol, "estado": estado},
        )

    if repositorio_usuarios.existe_email(email):
        return render_template(
            "usuario-formulario.html",
            error="Ya existe un usuario con ese correo electrónico.",
            usuario={"nombre": nombre, "email": email, "rol": rol, "estado": estado},
        )
    repositorio_usuarios.guardar_usuario(nombre, email, rol, estado)
    return redirect(url_for("listar_usuarios"))


@app.route("/usuarios/<int:usuario_id>/editar")
def editar_usuario(usuario_id):
    usuario = repositorio_usuarios.obtener_usuario_por_id(usuario_id)
    if usuario is None:
        return redirect(url_for("listar_usuarios"))
    return render_template("usuario-formulario.html", usuario=usuario)


@app.route("/usuarios/<int:usuario_id>/actualizar", methods=["POST"])
def actualizar_usuario(usuario_id):
    nombre = request.form.get("nombre", "").strip()
    email = request.form.get("email", "").strip()
    rol = request.form.get("rol", "Usuario")
    estado = request.form.get("estado", "Activo")

    if not re.match(r"^[a-zA-ZÀ-ÿ\s]{2,60}$", nombre):
        return render_template(
            "usuario-formulario.html",
            error="El nombre debe tener entre 2 y 60 caracteres.",
            usuario={"id": usuario_id, "nombre": nombre, "email": email, "rol": rol, "estado": estado},
        )
    if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
        return render_template(
            "usuario-formulario.html",
            error="Introduce un correo electrónico válido.",
            usuario={"id": usuario_id, "nombre": nombre, "email": email, "rol": rol, "estado": estado},
        )

    if repositorio_usuarios.existe_email(email, usuario_id):
        return render_template(
            "usuario-formulario.html",
            error="Ya existe otro usuario con ese correo electrónico.",
            usuario={"id": usuario_id, "nombre": nombre, "email": email, "rol": rol, "estado": estado},
        )
    repositorio_usuarios.actualizar_usuario(usuario_id, nombre, email, rol, estado)
    return redirect(url_for("listar_usuarios"))


@app.route("/usuarios/<int:usuario_id>/eliminar", methods=["POST"])
def eliminar_usuario(usuario_id):
    repositorio_usuarios.eliminar_usuario(usuario_id)
    return redirect(url_for("listar_usuarios"))

#---- operaciones de admin para reservas:
@app.route("/listar-reservas")
def listar_reservas():
    return render_template(
        "reservas.html",
        reservas=repositorio.obtener_reservas(),
        evento=None,
    )


@app.route("/eventos/<int:evento_id>/reservas")
def listar_reservas_evento(evento_id):
    evento = repositorio.obtener_evento_por_id(evento_id)
    if evento is None:
        return "El evento no existe.", 404

    return render_template(
        "reservas.html",
        reservas=repositorio.obtener_reservas_evento(evento_id),
        evento=evento,
    )

# estas dos lineas no haran falta en el hosting
app.config['DEBUG'] = True
if __name__ == "__main__":
    app.run()