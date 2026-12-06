"""PayFast web: a small payments API used in the Week 7 CI/CD lab."""
import os

import psycopg
from flask import Flask, jsonify, request

VERSION = "1.0.0"

app = Flask(__name__)


def get_conn():
    """Open a connection to PostgreSQL using the DB_* environment variables."""
    return psycopg.connect(
        host=os.environ.get("DB_HOST", "db"),
        port=int(os.environ.get("DB_PORT", "5432")),
        dbname=os.environ.get("DB_NAME", "payfast"),
        user=os.environ.get("DB_USER", "payfast"),
        password=os.environ.get("DB_PASSWORD", ""),
        connect_timeout=5,
    )


def init_db():
    """Create the payments table if it does not exist yet."""
    with get_conn() as conn:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS payments ("
            " id SERIAL PRIMARY KEY,"
            " amount NUMERIC(12, 2) NOT NULL,"
            " created_at TIMESTAMPTZ NOT NULL DEFAULT now())"
        )


@app.get("/health")
def health():
    return jsonify(status="ok", version=VERSION)


@app.post("/payments")
def add_payment():
    amount = request.get_json()["amount"]
    init_db()
    with get_conn() as conn:
        row = conn.execute(
            "INSERT INTO payments (amount) VALUES (%s) RETURNING id", (amount,)
        ).fetchone()
    return jsonify(id=row[0], amount=amount), 201


@app.get("/payments")
def list_payments():
    init_db()
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT id, amount FROM payments ORDER BY id DESC LIMIT 50"
        ).fetchall()
    return jsonify([{"id": r[0], "amount": float(r[1])} for r in rows])


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
