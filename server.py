import os
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash
from dotenv import load_dotenv
from modelo.dao.usuario_dao import UsuarioDAO
from modelo.dao.producto_dao import ProductoDAO

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "clave_por_defecto_cambiar")

usuario_dao = UsuarioDAO()
producto_dao = ProductoDAO()

# Decorador para proteger rutas privadas (Fase 3D)
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "nickname" not in session:
            flash("Debes iniciar sesión para acceder a esta página.", "warning")
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated_function

@app.route("/")
def index():
    session.clear()
    return redirect(url_for("login"))

# Fase 3C: Login y Logout
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        nickname = request.form.get("nickname", "").strip()
        password = request.form.get("password", "").strip()

        try:
            usuario = usuario_dao.validar(nickname, password)
            if usuario:
                session["nickname"] = usuario["nickname"]
                session["nombre"] = usuario["nombre"]
                flash(f"Bienvenido, {usuario['nombre']}.", "success")
                return redirect(url_for("productos"))
            else:
                flash("Usuario o contraseña incorrectos.", "danger")
        except Exception as e:
            flash(f"Error al conectar con la base de datos: {e}", "danger")

    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    flash("Has cerrado sesión correctamente.", "info")
    return redirect(url_for("login"))

# Fase 4: Listado y búsqueda de productos
@app.route("/productos")
@login_required
def productos():
    clave_buscar = request.args.get("buscar", "").strip()
    try:
        if clave_buscar:
            prod = producto_dao.buscar(clave_buscar)
            lista = [prod] if prod else []
        else:
            lista = producto_dao.consultar()
    except Exception as e:
        flash(f"Error al consultar productos: {e}", "danger")
        lista = []

    return render_template("productos.html", productos=lista, buscar=clave_buscar)

# Función auxiliar de validación en el servidor (Fase 5 y 6)
def _validar_datos_producto(clave, descripcion, unidad, precio_str, existencia_str):
    if not clave or len(clave) > 6:
        return "La clave es obligatoria y debe tener máximo 6 caracteres.", None, None
    if not descripcion or len(descripcion) > 80:
        return "La descripción es obligatoria y debe tener máximo 80 caracteres.", None, None
    if not unidad or len(unidad) > 10:
        return "La unidad es obligatoria y debe tener máximo 10 caracteres.", None, None
    try:
        precio = float(precio_str)
        if precio <= 0:
            return "El precio debe ser mayor a 0.", None, None
    except ValueError:
        return "El precio debe ser un número válido.", None, None

    try:
        existencia = int(existencia_str)
        if existencia <= 0:
            return "La existencia debe ser mayor a 0.", None, None
    except ValueError:
        return "La existencia debe ser un número entero válido.", None, None

    return None, precio, existencia

# Fase 5: Alta de producto
@app.route("/productos/nuevo", methods=["GET", "POST"])
@login_required
def nuevo_producto():
    if request.method == "POST":
        clave = request.form.get("clave", "").strip().upper()
        descripcion = request.form.get("descripcion", "").strip()
        unidad = request.form.get("unidad", "").strip()
        precio_str = request.form.get("precio", "").strip()
        existencia_str = request.form.get("existencia", "").strip()

        error, precio, existencia = _validar_datos_producto(clave, descripcion, unidad, precio_str, existencia_str)
        if error:
            flash(error, "danger")
            return render_template("producto_form.html", modo="nuevo", producto=request.form)

        try:
            aviso = producto_dao.insertar(clave, descripcion, unidad, precio, existencia)
            es_alerta = any(p in aviso.lower() for p in ("error", "existe", "vací"))
            tipo = "warning" if es_alerta else "success"
            flash(aviso, tipo)
            return redirect(url_for("productos"))
        except Exception as e:
            flash(f"No se pudo guardar el producto: {e}", "danger")
            return render_template("producto_form.html", modo="nuevo", producto=request.form)

    return render_template("producto_form.html", modo="nuevo", producto=None)

# Fase 6A: Edición de producto
@app.route("/productos/editar/<clave>", methods=["GET", "POST"])
@login_required
def editar_producto(clave):
    clave = clave.strip()
    producto_actual = producto_dao.buscar(clave)
    if not producto_actual:
        flash(f"El producto con clave '{clave}' no existe.", "danger")
        return redirect(url_for("productos"))

    if request.method == "POST":
        descripcion = request.form.get("descripcion", "").strip()
        unidad = request.form.get("unidad", "").strip()
        precio_str = request.form.get("precio", "").strip()
        existencia_str = request.form.get("existencia", "").strip()

        error, precio, existencia = _validar_datos_producto(clave, descripcion, unidad, precio_str, existencia_str)
        if error:
            flash(error, "danger")
            return render_template("producto_form.html", modo="editar", producto=producto_actual)

        try:
            aviso = producto_dao.modificar(clave, descripcion, unidad, precio, existencia)
            flash(aviso, "success")
            return redirect(url_for("productos"))
        except Exception as e:
            flash(f"Error al modificar producto: {e}", "danger")

    return render_template("producto_form.html", modo="editar", producto=producto_actual)

# Fase 6B: Eliminación de producto (solo POST)
@app.route("/productos/eliminar/<clave>", methods=["POST"])
@login_required
def eliminar_producto(clave):
    try:
        aviso = producto_dao.eliminar(clave.strip())
        flash(aviso, "success")
    except Exception as e:
        flash(f"Error al eliminar el producto: {e}", "danger")
    return redirect(url_for("productos"))

if __name__ == "__main__":
    app.run(debug=False)