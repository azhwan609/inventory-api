from fastapi import FastAPI, Depends, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from sqlalchemy import select, text
from database import Base, engine, get_db
from models import User, Warehouse, Product, Inventory, InventoryMovement
from schemas import (
    Token, ProductCreate, ProductOut, InventoryAdjust, InventoryReserve,
    InventoryTransfer, InventoryOut, MovementOut
)
from auth import hash_password, verify_password, create_access_token, get_current_user, require_role
import crud

app = FastAPI(title="Inventory API", version="1.0.0")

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
        InventoryOut(
            product_id=r.product_id,
            warehouse_id=r.warehouse_id,
            quantity=r.quantity,
            reserved=r.reserved,
            available=r.quantity - r.reserved,
            version=r.version
        ) for r in rows
    ]

@app.post("/inventory/adjust")
def adjust_inventory(data: InventoryAdjust, db: Session = Depends(get_db), user=Depends(require_role("admin"))):
    movement = crud.adjust(db, data.product_id, data.warehouse_id, data.delta, data.reason, data.idempotency_key)
    return movement

@app.post("/inventory/reserve")
def reserve_inventory(data: InventoryReserve, db: Session = Depends(get_db), user=Depends(require_role("admin", "operator"))):
    movement = crud.reserve(db, data.product_id, data.warehouse_id, data.qty, data.idempotency_key)
    return movement

@app.post("/inventory/release")
def release_inventory(data: InventoryReserve, db: Session = Depends(get_db), user=Depends(require_role("admin", "operator"))):
    movement = crud.release(db, data.product_id, data.warehouse_id, data.qty, data.idempotency_key)
    return movement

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
    total = int(sum(r.quantity for r in rows))
    reserved = int(sum(r.reserved for r in rows))
    return {"total_quantity": total, "total_reserved": reserved, "available": total - reserved}

@app.get("/cards/{card_number}")
def get_card(card_number: str, db: Session = Depends(get_db), user=Depends(get_current_user)):
    row = db.execute(
        text("SELECT holder_name, bank_name FROM cards WHERE card_number = :c"),
        {"c": card_number}
    ).first()
    if not row:
        raise HTTPException(404, "کارت یافت نشد")
    return {"card_number": card_number, "holder_name": row[0], "bank_name": row[1]}


# سرو کردن فایل‌های HTML از خود FastAPI
from pathlib import Path
app.mount("/static", StaticFiles(directory=str(Path(__file__).parent)), name="static")

BASE_DIR = Path(__file__).parent


@app.get("/", include_in_schema=False)
def root():
    """Serve the Mallet Dima home page at the site root."""
    return FileResponse(BASE_DIR / "malletdima.html")


@app.get("/malletdima.html", include_in_schema=False)
def malletdima_page():
    return FileResponse(BASE_DIR / "malletdima.html")


@app.get("/bank-transfer.html", include_in_schema=False)
def bank_transfer_page():
    return FileResponse(BASE_DIR / "bank-transfer.html")
