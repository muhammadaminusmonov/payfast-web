# payfast-web

A small payments API (Flask + PostgreSQL) used for the Week 7 CI/CD lab
(Pearson BTEC Level 6, Unit 4: DevOps).

## Run it

```bash
cp .env.example .env          # set your own DB_PASSWORD
docker compose up -d --build
curl -s localhost:8000/health
curl -s -X POST localhost:8000/payments -H 'Content-Type: application/json' -d '{"amount": 150000}'
```

## Tests

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
pytest -m "not integration"   # unit tests, no database
pytest -m integration         # needs DB_HOST, DB_PORT, DB_PASSWORD
```

Triggers test: this line came from a pull request.
