# Inventory API

FastAPI + SQLAlchemy inventory service with PostgreSQL/Neon support through pg8000, JWT authentication, role-based authorization, row-level locking, idempotency and movement audit records.

## Run

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Set DATABASE_URL to the real Neon URL in your shell or .env management.
uvicorn main:app --reload
```

When `DATABASE_URL` is unset, local development uses `sqlite:///./inventory.db`. Neon URLs are accepted as `postgresql://...` and converted to `postgresql+pg8000://...`; `?sslmode=require` is stripped. The example in `.env.example` is intentionally not a credential. Never commit real credentials.

Bootstrap credentials: `admin` / `admin123`; warehouses `WH-A` and `WH-B` (ids 1 and 2 in a fresh database). Login uses form fields `username` and `password`. Attach the returned token as `Authorization: Bearer <token>`. Stock reads require authentication; adjust/transfer require admin; reserve/release allow admin and operator.

All inventory state changes lock inventory rows with `SELECT ... FOR UPDATE` on PostgreSQL, use deterministic lock order for transfers, and write movements in the same transaction. Reserve/release record delta 0 because they change reserved stock, not on-hand quantity; each movement reason is `adjust`, `reserve`, `release`, `transfer_out`, or `transfer_in`. Transfers produce two audit rows using derived keys `<key>:out` and `<key>:in`, and return the transfer-out movement.
