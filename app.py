# Proyecto: Resolución de Integrales con Pasos
# Autor: Joel Báez
# Lenguaje: Python
# Librerías: Flask, Sympy
# Fecha: 2025

# app.py
from flask import Flask, render_template, request, jsonify
import integrador

app = Flask(__name__)

@app.route("/")
def index():
    # enviamos ejemplos para que el front genere los botones
    return render_template("index.html", ejemplos=integrador.ejemplos)

@app.route("/resolver", methods=["POST"])
def resolver():
    data = request.get_json()
    expr = data.get("expr")
    if not expr:
        return jsonify({"error": "No se recibió expresión"}), 400
    resultado = integrador.resolver_integral(expr)
    return jsonify(resultado)

if __name__ == "__main__":
    app.run(debug=True)
