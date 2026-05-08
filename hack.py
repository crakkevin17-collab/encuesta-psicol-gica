from dotenv import load_dotenv
import os
load_dotenv()  

import psycopg2
from flask import Flask, app, render_template, request, redirect


app = Flask(__name__) 


def get_connection():
    conn = psycopg2.connect(
        host=os.getenv("DB_HOST"),
        database=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        port=os.getenv("DB_PORT"),
        sslmode="require"
    )
    conn.autocommit = True
    return conn
print("HOST:", os.getenv("DB_HOST"))
print("DB:", os.getenv("DB_NAME"))
print("USER:", os.getenv("DB_USER"))
print("PASS:", os.getenv("DB_PASSWORD"))
print("PORT:", os.getenv("DB_PORT"))

# ------------------ PREGUNTAS ------------------
preguntas = [
    f"Pregunta {i+1}: ¿Cómo te sientes en el entorno universitario?"
    for i in range(30)
]

# ------------------ HOME ------------------
@app.route("/")
def index():
    return render_template("index.html")

# ------------------ LOGIN ------------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        conexion = get_connection()
        cursor = conexion.cursor()

        try:
            cursor.execute(
                "SELECT * FROM cuenta WHERE email=%s AND password=%s",
                (request.form["email"], request.form["password"])
            )
            usuario = cursor.fetchone()

            if usuario:
                return redirect("/encuesta")
            else:
                return "Datos incorrectos"

        except Exception as e:
            print("ERROR REAL:", e)
            return "Error"

        finally:
            cursor.close()
            conexion.close()

    return render_template("login.html")
    return render_template("login.html")

# ------------------ REGISTRO ------------------
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        conexion = get_connection()
        cursor = conexion.cursor()

        try:
            cursor.execute(
                "INSERT INTO cuenta (email, password) VALUES (%s, %s)",
                (request.form["email"], request.form["password"])
            )
            return redirect("/")

        except Exception as e:
            print("ERROR REAL:", e)
            return "Error en registro"

        finally:
            cursor.close()
            conexion.close()

    return render_template("register.html")

# ------------------ ENCUESTA ------------------
@app.route("/encuesta", methods=["GET", "POST"])
def encuesta():
    conexion = get_connection()
    cursor = conexion.cursor()

    if request.method == "POST":
        try:
            respuestas = request.form.getlist("respuesta")

            for i, r in enumerate(respuestas):
                cursor.execute(
                    "INSERT INTO respuestas (pregunta, respuesta) VALUES (%s, %s)",
                    (preguntas[i], r)
                )

            conexion.commit()
            return "Encuesta completada"

        except Exception as e:
            conexion.rollback()
            print("ERROR REAL:", e)
            return "Error en encuesta"

        finally:
            cursor.close()
            conexion.close()

    return render_template("encuesta.html", preguntas=preguntas)

# ------------------ RUN (IMPORTANTE PARA RENDER) ------------------
if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)