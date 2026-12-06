"""PayFast web: a small payments API used in the Week 7 CI/CD lab."""
import os
from decimal import Decimal, InvalidOperation

import psycopg
from flask import Flask, jsonify, request

VERSION = "1.0.0"
MAX_AMOUNT = Decimal(100000000)  # largest single payment, in sum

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


def parse_amount(value):
    """Return a valid payment amount as Decimal, or raise ValueError."""
    try:
        amount = Decimal(str(value))
    except InvalidOperation:
        raise ValueError("amount must be a number") from None
    if not amount.is_finite() or amount <= 0:
        raise ValueError("amount must be greater than 0")
    if amount > MAX_AMOUNT:
        raise ValueError("amount is too large")
    if amount.as_tuple().exponent < -2:
        raise ValueError("amount has more than 2 decimal places")
    return amount


@app.get("/health")
def health():
    return jsonify(status="ok", version=VERSION)


@app.post("/payments")
def add_payment():
    data = request.get_json(silent=True) or {}
    try:
        amount = parse_amount(data.get("amount"))
    except ValueError as err:
        return jsonify(error=str(err)), 400
    init_db()
    with get_conn() as conn:
        row = conn.execute(
            "INSERT INTO payments (amount) VALUES (%s) RETURNING id", (amount,)
        ).fetchone()
    return jsonify(id=row[0], amount=float(amount)), 201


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
