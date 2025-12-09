import sqlite3
from datetime import datetime
from pathlib import Path

from flask import Flask, jsonify, render_template, request

app = Flask(__name__)
BASE_DIR = Path(__file__).resolve().parent
DATABASE = BASE_DIR / "delivery.db"


def init_db():
    connection = sqlite3.connect(DATABASE)
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS coefficients (
            id INTEGER PRIMARY KEY CHECK (id = 1),
            distance_coefficient REAL NOT NULL,
            weight_coefficient REAL NOT NULL
        )
        """
    )
    row = connection.execute(
        "SELECT distance_coefficient, weight_coefficient FROM coefficients WHERE id = 1"
    ).fetchone()
    if row is None:
        connection.execute(
            "INSERT INTO coefficients (id, distance_coefficient, weight_coefficient) VALUES (1, ?, ?)",
            (0.5, 0.5),
        )
    connection.commit()
    connection.close()


def get_coefficients():
    connection = sqlite3.connect(DATABASE)
    row = connection.execute(
        "SELECT distance_coefficient, weight_coefficient FROM coefficients WHERE id = 1"
    ).fetchone()
    connection.close()
    if row:
        return (row[0], row[1])
    return (0.5, 0.5)


def update_coefficients(distance_value, weight_value):
    connection = sqlite3.connect(DATABASE)
    connection.execute(
        """
        UPDATE coefficients
        SET distance_coefficient = ?, weight_coefficient = ?
        WHERE id = 1
        """,
        (distance_value, weight_value),
    )
    connection.commit()
    connection.close()


init_db()


@app.route("/")
def index():
    distance_coefficient, weight_coefficient = get_coefficients()
    return render_template(
        "index.html",
        distance_coefficient=distance_coefficient,
        weight_coefficient=weight_coefficient,
        current_year=datetime.now().year,
    )


@app.route("/calculate", methods=["POST"])
def calculate():
    payload = request.get_json(silent=True) or {}
    distance = payload.get("distance")
    weight = payload.get("weight")

    try:
        distance_value = float(distance)
        weight_value = float(weight)
    except (TypeError, ValueError):
        return jsonify({"error": "Enter numeric values for distance and weight."}), 400

    if distance_value < 0 or weight_value < 0:
        return jsonify({"error": "Use positive numbers for the delivery request."}), 400

    distance_coefficient, weight_coefficient = get_coefficients()
    price = distance_coefficient * distance_value + weight_coefficient * weight_value

    return jsonify({"price": round(price, 2)})


@app.route("/admin", methods=["GET", "POST"])
def admin():
    message = None
    error = None

    if request.method == "POST":
        distance_value = request.form.get("distance_coefficient")
        weight_value = request.form.get("weight_coefficient")

        try:
            distance_number = float(distance_value)
            weight_number = float(weight_value)
        except (TypeError, ValueError):
            error = "Values must be numeric."
        else:
            update_coefficients(distance_number, weight_number)
            message = "Coefficients updated."

    distance_coefficient, weight_coefficient = get_coefficients()
    return render_template(
        "admin.html",
        distance_coefficient=distance_coefficient,
        weight_coefficient=weight_coefficient,
        message=message,
        error=error,
        current_year=datetime.now().year,
    )


if __name__ == "__main__":
    import os

    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=True)
