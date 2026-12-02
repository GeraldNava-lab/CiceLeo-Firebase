import os
import json
import requests
import stripe
import psycopg2
from psycopg2.extras import RealDictCursor
import google.auth.transport.requests
from google_auth_oauthlib.flow import Flow
from google.oauth2 import id_token
from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from authlib.integrations.flask_client import OAuth
from config import DB_CONFIG

# 1. Configuración de entorno
os.environ['OAUTHLIB_INSECURE_TRANSPORT'] = '1'

# 2. Crear la aplicación
app = Flask(__name__)
app.secret_key = os.urandom(24)

# 3. OAuth
oauth = OAuth(app)

# ========================================================
# --- CONFIGURACIÓN GOOGLE (CORREGIDA) ---
# ========================================================

GOOGLE_CLIENT_ID = "://googleusercontent.com"
GOOGLE_CLIENT_SECRET = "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"

flow = Flow.from_client_config(
    client_config={
        "web": {
            "client_id": GOOGLE_CLIENT_ID,
            "client_secret": GOOGLE_CLIENT_SECRET,
            "auth_uri": "https://google.com",
            "token_uri": "https://googleapis.com",
        }
    },
    scopes=[
        "openid",
        "https://googleapis.com",
        "https://googleapis.com"
    ]
)

flow.redirect_uri = "http://localhost:5000/google-auth"

# --- FUNCIÓN DE CONEXIÓN A SUPABASE (POSTGRESQL) ---
def obtener_conexion():
    return psycopg2.connect(
        host=DB_CONFIG["host"],
        port=DB_CONFIG["port"],
        user=DB_CONFIG["user"],
        password=DB_CONFIG["password"],
        database=DB_CONFIG["database"]
    )

# --- CONFIGURACIÓN PARA ARCHIVOS JSON ---
UPLOAD_FOLDER = "uploads"
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# --- CONFIGURACION DE STRIPE ---
stripe.api_key = ""

# ------------------ INICIO ------------------
@app.route('/')
def index():
    return render_template('index.html')

# ------------------ LOGIN GOOGLE ------------------
@app.route('/login-google')
def login_google():
    authorization_url, state = flow.authorization_url()
    session["state"] = state
    return redirect(authorization_url)

# ------------------ CALLBACK GOOGLE ------------------
@app.route('/google-auth')
def google_auth():
    try:
        # 1. Obtener token
        flow.fetch_token(authorization_response=request.url)

        # 2. Obtener info del usuario
        credentials = flow.credentials
        token_request = google.auth.transport.requests.Request()

        id_info = id_token.verify_oauth2_token(
            id_token=credentials.id_token,  
            request=token_request,
            audience=GOOGLE_CLIENT_ID
        )

        correo = id_info.get("email")
        nombre = id_info.get("name")

        # 3. Guardar en BD
        conexion = obtener_conexion()
        cursor = conexion.cursor(cursor_factory=RealDictCursor)

        cursor.execute("SELECT * FROM usuarios_app WHERE correo=%s", (correo,))
        usuario = cursor.fetchone()

        if not usuario:
            query = "INSERT INTO usuarios_app (nombre_completo, correo, contraseña) VALUES (%s, %s, %s)"
            cursor.execute(query, (nombre, correo, 'GOOGLE_USER'))
            conexion.commit()

        cursor.close()
        conexion.close()

        # 4. Crear sesión
        session['usuario'] = correo
        return redirect(url_for('principal'))

    except Exception as e:
        print(f"Error en Google Auth: {e}")
        return f"Error en el login: {e}", 500

# ------------------ LOGIN TRADICIONAL ------------------
@app.route('/login', methods=['POST'])
def login():
    correo = request.form['correo']
    contraseña = request.form['contraseña']
    conexion = obtener_conexion()
    cursor = conexion.cursor(cursor_factory=RealDictCursor)
    query = "SELECT * FROM usuarios_app WHERE correo=%s AND contraseña=%s"
    cursor.execute(query, (correo, contraseña))
    usuario = cursor.fetchone()
    cursor.close()
    conexion.close()
    
    if usuario:
        session['usuario'] = correo
        return redirect(url_for('principal'))
    else:
        return '<script>alert("Usuario no existe o contraseña incorrecta"); window.location = "/";</script>'

# ------------------ PRINCIPAL ------------------
@app.route('/principal')
def principal():
    if 'usuario' in session:
        return render_template('principal.html')
    return redirect(url_for('index'))

@app.route('/mapa')
def mapa():
    if 'usuario' not in session:
        return redirect(url_for('index'))
    return render_template('mapa.html')

# ------------------ REGISTRO ------------------
@app.route('/registrar_usuario', methods=['POST'])
def registrar_usuario():
    nombre_completo = request.form['nombre_completo']
    correo = request.form['correo']
    usuario = request.form['usuario']
    contraseña = request.form['contraseña']
    try:
        conexion = obtener_conexion()
        cursor = conexion.cursor()
        query = "INSERT INTO usuarios_app(nombre_completo, correo, usuario, contraseña) VALUES (%s, %s, %s, %s)"
        cursor.execute(query, (nombre_completo, correo, usuario, contraseña))
        conexion.commit()
        cursor.close()
        conexion.close()
        return '<script>alert("Usuario registrado correctamente"); window.location = "/";</script>'
    except Exception as e:
        return f'<script>alert("Error: {e}"); window.location = "/";</script>'

# ------------------ JSON ------------------
@app.route('/registrar_con_json', methods=['POST'])
def registrar_con_json():
    data = request.get_json()
    nombre = data.get('nombre')
    archivo_path = os.path.join(UPLOAD_FOLDER, f"{nombre}.json")
    with open(archivo_path, "w") as f:
        json.dump(data, f, indent=4)
    try:
        requests.post("http://localhost:5001/recibir", files={"file": open(archivo_path, 'rb')}, timeout=2)
    except:
        pass
    return jsonify({"mensaje": "JSON creado correctamente"})

# ------------------ LECCIONES ------------------
@app.route('/lecciones')
def lecciones_page():
    if 'usuario' not in session:
        return redirect(url_for('index'))
    conexion = obtener_conexion()
    cursor = conexion.cursor(cursor_factory=RealDictCursor)
    cursor.execute("SELECT * FROM lecciones")
    lecciones = cursor.fetchall()
    cursor.close()
    conexion.close()
    return render_template('lecciones_lista.html', lecciones=lecciones)

# ------------------ PROGRESO ------------------
@app.route('/progreso')
def mostrar_progreso():
    if 'usuario' not in session:
        return redirect(url_for('index'))
    correo = session['usuario']
    conexion = obtener_conexion()
    cursor = conexion.cursor(cursor_factory=RealDictCursor)
    query = "SELECT l.nombre, p.fecha FROM progreso p JOIN lecciones l ON p.id_leccion = l.id WHERE p.correo_usuario = %s"
    cursor.execute(query, (correo,))
    lecciones_completadas = cursor.fetchall()
    cursor.close()
    conexion.close()
    return render_template('progreso.html', nombre_usuario=correo, lecciones_completadas=lecciones_completadas, porcentaje=len(lecciones_completadas) * 10)

# ------------------ TIENDA ------------------
@app.route('/tienda')
def tienda():
    if 'usuario' not in session:
        return redirect(url_for('index'))
    conexion = obtener_conexion()
    cursor = conexion.cursor(cursor_factory=RealDictCursor)
    cursor.execute("SELECT * FROM productos")
    productos = cursor.fetchall()
    cursor.close()
    conexion.close()
    return render_template('tienda.html', productos=productos)

@app.route('/carrito')
def ver_carrito():
    if 'usuario' not in session:
        return redirect(url_for('index'))
    carrito = session.get('carrito', [])
    total = sum(item['precio'] for item in carrito)
    return render_template('carrito.html', productos=carrito, total=total)

@app.route('/agregar_al_carrito/<int:id_producto>')
def agregar_al_carrito(id_producto):
    conexion = obtener_conexion()
    cursor = conexion.cursor(cursor_factory=RealDictCursor)
    cursor.execute("SELECT * FROM productos WHERE id=%s", (id_producto,))
    producto = cursor.fetchone()
    if producto:
        carrito = session.get('carrito', [])
        carrito.append(producto)
        session['carrito'] = carrito
        session.modified = True
    cursor.close()
    conexion.close()
    return redirect(url_for('ver_carrito'))

# ------------------ PAGOS ------------------
@app.route('/checkout_pago')
def checkout_pago():
    return render_template('checkout.html')

@app.route("/create-payment-intent", methods=["POST"])
def create_payment():
    intent = stripe.PaymentIntent.create(amount=5000, currency="mxn", automatic_payment_methods={"enabled": True})
    return jsonify({"clientSecret": intent.client_secret})

# --- RUTA PARA EL BOTÓN DE CONFIRMAR CANJE ---
@app.route('/confirmar-canje', methods=['POST'])
def confirmar_canje():
    try:
        checkout_session = stripe.checkout.Session.create(
            line_items=[{
                'price_data': {
                    'currency': 'mxn',
                    'product_data': {'name': 'Un Cuento Para Cada Letra'},
                    'unit_amount': 5000,  # $50.00 MXN
                },
                'quantity': 1,
            }],
            mode='payment',
            success_url='http://localhost:5000/exito',
            cancel_url='http://localhost:5000/carrito',
        )
        return redirect(checkout_session.url, code=302)
    except Exception as e:
        return str(e)

@app.route('/exito')
def exito():
    return render_template('exito.html')

# ------------------ BOT (IA) ------------------
@app.route('/preguntar_bot', methods=['POST'])
def preguntar_bot():
    datos = request.get_json()
    mensaje = datos.get('mensaje', '').lower()
    
    if "ayuda" in mensaje or "no puedo" in mensaje:
        respuesta = "No te preocupes, yo te ayudo. Mira la imagen roja, es una señal de ALTO."
    elif "qué dice" in mensaje or "que dice" in mensaje:
        respuesta = "La palabra es ALTO. Se usa para que los coches se detengan."
    elif "bien" in mensaje or "gracias" in mensaje:
        respuesta = "¡De nada! Lo estás haciendo muy bien."
    elif "alto" in mensaje:
        respuesta = "¡Exacto! Esa es la palabra."
    else:
        respuesta = f"Te escuché decir {mensaje}. Intenta decir ALTO."
        
    return jsonify({"respuesta": respuesta})
# ------------------ LOGOUT ------------------

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True, port=5000)
