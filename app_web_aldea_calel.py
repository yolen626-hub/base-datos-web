from flask import Flask, render_template, request, redirect, url_for, flash
import psycopg2
import os

app = Flask(__name__)
app.secret_key = "aldea_calel_secret"

# -------------------------------
# CONEXIÓN A POSTGRESQL
# -------------------------------
DATABASE_URL = os.environ.get("DATABASE_URL")

def get_connection():
    return psycopg2.connect(DATABASE_URL, sslmode="require")

# -------------------------------
# CREAR TABLA SI NO EXISTE
# -------------------------------
def crear_tabla():
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS casas (
                id SERIAL PRIMARY KEY,
                numero_casa VARCHAR(50) UNIQUE NOT NULL,
                propietario VARCHAR(100) NOT NULL,
                paraje VARCHAR(100),
                habitada VARCHAR(20),
                miembros TEXT
            )
        """)
        conn.commit()
        cur.close()
        conn.close()
    except Exception as e:
        print("Error al crear tabla:", e)

crear_tabla()

# -------------------------------
# RUTAS PRINCIPALES
# -------------------------------
@app.route("/")
def index():
    busqueda = request.args.get("buscar", "")
    conn = get_connection()
    cur = conn.cursor()
    if busqueda:
        query = """
            SELECT * FROM casas
            WHERE LOWER(numero_casa) LIKE %s
            OR LOWER(propietario) LIKE %s
            OR LOWER(paraje) LIKE %s
        """
        cur.execute(query, (f"%{busqueda.lower()}%", f"%{busqueda.lower()}%", f"%{busqueda.lower()}%"))
    else:
        cur.execute("SELECT * FROM casas ORDER BY paraje, numero_casa ASC")
    registros = cur.fetchall()
    cur.close()
    conn.close()
    return render_template("index.html", registros=registros, busqueda=busqueda)

@app.route("/agregar", methods=["POST"])
def agregar():
    numero = request.form["numero"].strip()
    nombre = request.form["nombre"].strip()
    paraje = request.form["paraje"].strip()
    habitada = request.form["habitada"].strip()
    miembros = request.form["miembros"].strip()

    if not numero or not nombre:
        flash("Por favor, completa todos los campos obligatorios.", "warning")
        return redirect(url_for("index"))

    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO casas (numero_casa, propietario, paraje, habitada, miembros)
            VALUES (%s, %s, %s, %s, %s)
        """, (numero, nombre, paraje, habitada, miembros))
        conn.commit()
        cur.close()
        conn.close()
        flash("✅ Registro agregado correctamente.", "success")
    except psycopg2.errors.UniqueViolation:
        flash("⚠️ Ya existe una casa con ese número.", "warning")
    except Exception as e:
        flash(f"Error: {e}", "danger")

    return redirect(url_for("index"))

@app.route("/editar/<int:id>", methods=["POST"])
def editar(id):
    numero = request.form["numero"].strip()
    nombre = request.form["nombre"].strip()
    paraje = request.form["paraje"].strip()
    habitada = request.form["habitada"].strip()
    miembros = request.form["miembros"].strip()

    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        UPDATE casas
        SET numero_casa=%s, propietario=%s, paraje=%s, habitada=%s, miembros=%s
        WHERE id=%s
    """, (numero, nombre, paraje, habitada, miembros, id))
    conn.commit()
    cur.close()
    conn.close()
    flash("✏️ Registro editado correctamente.", "success")
    return redirect(url_for("index"))

@app.route("/eliminar/<int:id>")
def eliminar(id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM casas WHERE id=%s", (id,))
    conn.commit()
    cur.close()
    conn.close()
    flash("🗑️ Registro eliminado correctamente.", "success")
    return redirect(url_for("index"))

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
