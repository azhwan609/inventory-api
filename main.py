from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from sqlalchemy import select
from database import Base, engine, get_db
from models import User, Warehouse, Product, Inventory, InventoryMovement
from schemas import Token, ProductCreate, ProductOut, InventoryAdjust, InventoryReserve, InventoryTransfer, InventoryOut, MovementOut
from auth import hash_password, verify_password, create_access_token, get_current_user, require_role
import crud

app = FastAPI(title="Inventory API", version="1.0.0")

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

@app.post("/products", response_model=ProductOut, status_code=200)
def create_product(data: ProductCreate, db: Session = Depends(get_db), user=Depends(get_current_user)):
    if db.scalar(select(Product).where(Product.sku == data.sku)):
        raise HTTPException(409, "SKU already exists")
    product = Product(**data.model_dump()); db.add(product); db.commit(); db.refresh(product); return product

@app.get("/products/{product_id}/inventory", response_model=list[InventoryOut])
def get_inventory(product_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    if not db.get(Product, product_id): raise HTTPException(404, "Product not found")
    return db.scalars(select(Inventory).where(Inventory.product_id == product_id).order_by(Inventory.warehouse_id)).all()

@app.post("/inventory/adjust", response_model=MovementOut)
def inventory_adjust(data: InventoryAdjust, db: Session = Depends(get_db), user=Depends(require_role("admin"))):
    return crud.adjust(db, data.product_id, data.warehouse_id, data.delta, data.idempotency_key)

@app.post("/inventory/reserve", response_model=MovementOut)
def inventory_reserve(data: InventoryReserve, db: Session = Depends(get_db), user=Depends(require_role("admin", "operator"))):
    return crud.reserve(db, data.product_id, data.warehouse_id, data.qty, data.idempotency_key)

@app.post("/inventory/release", response_model=MovementOut)
def inventory_release(data: InventoryReserve, db: Session = Depends(get_db), user=Depends(require_role("admin", "operator"))):
    return crud.release(db, data.product_id, data.warehouse_id, data.qty, data.idempotency_key)

@app.post("/inventory/transfer", response_model=MovementOut)
def inventory_transfer(data: InventoryTransfer, db: Session = Depends(get_db), user=Depends(require_role("admin"))):
    return crud.transfer(db, data.product_id, data.from_warehouse, data.to_warehouse, data.qty, data.idempotency_key)

@app.get("/health")
def health(): return {"status": "ok"}
