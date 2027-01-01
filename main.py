from pathlib import Path

import os
import time
import unicodedata
import uuid
from collections import deque
from datetime import datetime, timezone
from threading import Lock

import httpx
from fastapi import Depends, FastAPI, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.security import OAuth2PasswordRequestForm
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from sqlalchemy import select, text
from sqlalchemy.orm import Session

import crud
from auth import create_access_token, get_current_user, hash_password, require_role, verify_password
from database import Base, engine, get_db
from models import Inventory, InventoryMovement, Product, User, Warehouse
from schemas import InventoryAdjust, InventoryOut, InventoryReserve, InventoryTransfer, MovementOut, ProductCreate, ProductOut, Token

BASE_DIR = Path(__file__).parent

app = FastAPI(title="Inventory API", version="1.0.0")

_REFIR_LOOKUP_TIMES = deque()
_REFIR_LOOKUP_DAY = datetime.now(timezone.utc).date()
_REFIR_LOOKUP_DAILY_COUNT = 0
_REFIR_LOOKUP_LOCK = Lock()

class RefirCardLookup(BaseModel):
    cardNumber: str = Field(min_length=1, max_length=64)

# Same-origin frontend on Render + local dev. "*" also covers any Render subdomain.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)
    with next(get_db()) as db:
        if not db.scalar(select(User).where(User.username == "admin")):
            db.add(User(username="admin", hashed_password=hash_password("admin123"), role="admin"))
        for code in ("WH-A", "WH-B"):
            if not db.scalar(select(Warehouse).where(Warehouse.code == code)):
                db.add(Warehouse(code=code, name=code))
        # Demo balance lives on product 1 / warehouse 1; seed it on a fresh DB so
        # /inventory/adjust never fails on a missing FK target.
        if not db.scalar(select(Product).where(Product.sku == "SKU1")):
            db.add(Product(sku="SKU1", name="Widget", price=1999))
        # Demo balance: seed once on a fresh DB (e.g. a new Neon project) so
        # /inventory/summary returns the live balance instead of 0. Only runs
        # when the inventory row is missing; never resets an existing balance.
        db.flush()
        _product = db.scalar(select(Product).where(Product.sku == "SKU1"))
        _warehouse = db.scalar(select(Warehouse).where(Warehouse.code == "WH-A"))
        if _product is not None and _warehouse is not None and not db.scalar(
            select(Inventory).where(Inventory.product_id == _product.id, Inventory.warehouse_id == _warehouse.id)
        ):
            db.add(Inventory(product_id=_product.id, warehouse_id=_warehouse.id, quantity=150_000_000_000, reserved=0, version=1))
            if not db.scalar(select(InventoryMovement).where(InventoryMovement.idempotency_key == "initial_balance_seed_v1")):
                db.add(InventoryMovement(product_id=_product.id, warehouse_id=_warehouse.id, delta=150_000_000_000, reason="initial_balance", idempotency_key="initial_balance_seed_v1"))
        db.commit()


@app.post("/auth/login", response_model=Token)
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.username == form.username))
    if not user or not verify_password(form.password, user.hashed_password):
        raise HTTPException(401, "Incorrect username or password")
    return Token(access_token=create_access_token(user.username))


@app.post("/products", response_model=ProductOut, status_code=201)
def create_product(data: ProductCreate, db: Session = Depends(get_db), user=Depends(require_role("admin", "operator"))):
    if db.scalar(select(Product).where(Product.sku == data.sku)):
        raise HTTPException(409, "SKU already exists")
    product = Product(sku=data.sku, name=data.name, price=data.price)
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


@app.get("/products", response_model=list[ProductOut])
def list_products(db: Session = Depends(get_db), user=Depends(get_current_user)):
    return db.scalars(select(Product)).all()


@app.get("/products/{product_id}/inventory", response_model=list[InventoryOut])
def get_inventory(product_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    rows = db.scalars(select(Inventory).where(Inventory.product_id == product_id)).all()
    return [
        InventoryOut(product_id=r.product_id, warehouse_id=r.warehouse_id, quantity=int(r.quantity), reserved=int(r.reserved), available=int(r.quantity - r.reserved), version=r.version)
        for r in rows
    ]


def _movement_payload(m):
    return {
        "id": m.id,
        "product_id": m.product_id,
        "warehouse_id": m.warehouse_id,
        "delta": int(m.delta),
        "reason": m.reason,
        "idempotency_key": m.idempotency_key,
        "created_at": m.created_at,
        "trace_id": f"TRX-{m.id}",
        "status": "success",
    }


@app.post("/inventory/adjust")
def adjust_inventory(data: InventoryAdjust, db: Session = Depends(get_db), user=Depends(require_role("admin"))):
    # Accepts delta, reason and idempotency_key (see schemas.InventoryAdjust).
    # quantity/reserved/delta columns are BigInteger (see models.py).
    movement = crud.adjust(db, data.product_id, data.warehouse_id, data.delta, data.reason, data.idempotency_key)
    return _movement_payload(movement)


@app.post("/inventory/reserve")
def reserve_inventory(data: InventoryReserve, db: Session = Depends(get_db), user=Depends(require_role("admin", "operator"))):
    return _movement_payload(crud.reserve(db, data.product_id, data.warehouse_id, data.qty, data.idempotency_key))


@app.post("/inventory/release")
def release_inventory(data: InventoryReserve, db: Session = Depends(get_db), user=Depends(require_role("admin", "operator"))):
    return _movement_payload(crud.release(db, data.product_id, data.warehouse_id, data.qty, data.idempotency_key))


@app.post("/inventory/transfer")
def transfer_inventory(data: InventoryTransfer, db: Session = Depends(get_db), user=Depends(require_role("admin"))):
    crud.transfer(db, data.product_id, data.from_warehouse_id, data.to_warehouse_id, data.qty, data.idempotency_key)
    return {"status": "ok"}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/movements", response_model=list[MovementOut])
def list_movements(db: Session = Depends(get_db), user=Depends(get_current_user)):
    return db.scalars(select(InventoryMovement).order_by(InventoryMovement.id.desc()).limit(50)).all()


@app.get("/inventory/summary")
def inventory_summary(db: Session = Depends(get_db), user=Depends(get_current_user)):
    rows = db.scalars(select(Inventory)).all()
    total = int(sum(int(r.quantity) for r in rows))
    reserved = int(sum(int(r.reserved) for r in rows))
    return {"total_quantity": total, "total_reserved": reserved, "available": total - reserved, "balance": total}


@app.get("/cards/{card_number}")
def get_card(card_number: str, db: Session = Depends(get_db), user=Depends(get_current_user)):
    try:
        row = db.execute(text("SELECT holder_name, bank_name FROM cards WHERE card_number = :c"), {"c": card_number}).first()
    except Exception:
        db.rollback()
        row = None
    if not row:
        raise HTTPException(404, "کارت یافت نشد")
    return {"card_number": card_number, "holder_name": row[0], "bank_name": row[1]}


def _normalize_refir_card_number(value: str) -> str:
    digits = []
    for char in value:
        if char.isdecimal():
            try:
                digits.append(str(unicodedata.digit(char)))
            except (TypeError, ValueError):
                raise HTTPException(422, "شماره کارت باید شامل ۱۶ رقم باشد.")
        elif char.isspace() or char in "-\u200c\u200f":
            continue
        else:
            raise HTTPException(422, "شماره کارت باید شامل ۱۶ رقم باشد.")
    card_number = "".join(digits)
    if len(card_number) != 16:
        raise HTTPException(422, "شماره کارت باید شامل ۱۶ رقم باشد.")
    return card_number


def _positive_limit(name: str, default: int) -> int:
    try:
        return max(1, int(os.getenv(name, str(default))))
    except (TypeError, ValueError):
        return default


def _consume_refir_lookup_budget() -> None:
    global _REFIR_LOOKUP_DAY, _REFIR_LOOKUP_DAILY_COUNT
    now = time.monotonic()
    today = datetime.now(timezone.utc).date()
    minute_limit = _positive_limit("REFIR_MAX_LOOKUPS_PER_MINUTE", 10)
    daily_limit = _positive_limit("REFIR_MAX_LOOKUPS_PER_DAY", 50)
    with _REFIR_LOOKUP_LOCK:
        if today != _REFIR_LOOKUP_DAY:
            _REFIR_LOOKUP_DAY = today
            _REFIR_LOOKUP_DAILY_COUNT = 0
        while _REFIR_LOOKUP_TIMES and now - _REFIR_LOOKUP_TIMES[0] >= 60:
            _REFIR_LOOKUP_TIMES.popleft()
        if len(_REFIR_LOOKUP_TIMES) >= minute_limit:
            raise HTTPException(429, "تعداد استعلام‌ها زیاد است؛ کمی بعد دوباره تلاش کن.")
        if _REFIR_LOOKUP_DAILY_COUNT >= daily_limit:
            raise HTTPException(429, "سقف روزانه استعلام نام تکمیل شده است.")
        _REFIR_LOOKUP_TIMES.append(now)
        _REFIR_LOOKUP_DAILY_COUNT += 1


@app.post("/api/card-to-name")
async def refir_card_to_name(data: RefirCardLookup, response: Response):
    response.headers["Cache-Control"] = "no-store"
    card_number = _normalize_refir_card_number(data.cardNumber)
    api_key = os.getenv("REFIR_API_KEY", "").strip()
    key_body = api_key[len("vf_live_"):] if api_key.startswith("vf_live_") else ""
    if len(key_body) != 40 or not key_body.isascii() or not key_body.isalnum():
        raise HTTPException(503, "کلید زندهٔ Refir در تنظیمات سرور موجود یا معتبر نیست.")

    _consume_refir_lookup_budget()
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Idempotency-Key": f"cardname-{uuid.uuid4().hex}",
        "Content-Type": "application/json",
        "Accept": "application/json",
    }
    try:
        async with httpx.AsyncClient(timeout=12.0, follow_redirects=False) as client:
            upstream = await client.post(
                "https://refir.ir/api/v1/inquiries/card_to_name",
                headers=headers,
                json={"cardNumber": card_number},
            )
    except httpx.TimeoutException:
        raise HTTPException(504, "زمان استعلام تمام شد؛ کمی بعد دوباره تلاش کن.")
    except httpx.RequestError:
        raise HTTPException(502, "ارتباط با سرویس استعلام برقرار نشد.")

    if upstream.status_code == 429:
        raise HTTPException(429, "سقف درخواست سرویس Refir رسیده است؛ کمی بعد دوباره تلاش کن.")
    if upstream.status_code in (401, 403):
        raise HTTPException(502, "کلید Refir معتبر نیست یا دسترسی card_to_name ندارد.")
    if upstream.status_code in (400, 422):
        raise HTTPException(422, "سرویس Refir این شماره کارت را نپذیرفت.")
    if upstream.status_code >= 400:
        raise HTTPException(502, "سرویس Refir موقتاً در دسترس نیست.")

    try:
        payload = upstream.json()
        owner_name = payload.get("result", {}).get("ownerName")
    except (ValueError, AttributeError, TypeError):
        owner_name = None
    if not isinstance(owner_name, str) or not owner_name.strip():
        raise HTTPException(502, "نام دریافت‌کننده از سرویس دریافت نشد.")
    return {"ownerName": owner_name.strip()[:120]}


def _html(name: str) -> HTMLResponse:
    # no-cache: browsers must pick up new frontend builds right after a Render deploy.
    html = (BASE_DIR / name).read_text(encoding="utf-8")
    html = html.replace("</body>", '<script src="/static/dime-app.js?v=3"></script><script src="/static/dime-home.js?v=1"></script></body>')
    return HTMLResponse(html, headers={"Cache-Control": "no-cache, no-store, must-revalidate"})


@app.get("/", include_in_schema=False)
def root():
    return _html("malletdima.html")


@app.get("/malletdima.html", include_in_schema=False)
def malletdima_page():
    return _html("malletdima.html")


@app.get("/bank-transfer.html", include_in_schema=False)
def bank_transfer_page():
    # Inject the bank-logo restoration script (served from /static).
    html = (BASE_DIR / "bank-transfer.html").read_text(encoding="utf-8")
    html = html.replace("</body>", '<script src="/static/bank-restore.js?v=4"></script><script src="/static/dime-app.js?v=3"></script><script src="/static/dime-home.js?v=1"></script></body>')
    return HTMLResponse(html, headers={"Cache-Control": "no-cache, no-store, must-revalidate"})


# Explicit routes BEFORE the /static mount so the logo script is also
# injected when the page is opened via /static/bank-transfer.html.
@app.get("/static/bank-transfer.html", include_in_schema=False)
def static_bank_transfer_page():
    return bank_transfer_page()


@app.get("/static/malletdima.html", include_in_schema=False)
def static_malletdima_page():
    return _html("malletdima.html")


# /static/* (bank-restore.js, assets/bank-logos-source.html, raw HTML files)
app.mount("/static", StaticFiles(directory=str(BASE_DIR)), name="static")
