from datetime import datetime
from sqlalchemy import select
from sqlalchemy.orm import Session
from fastapi import HTTPException
from models import Inventory, InventoryMovement

def _movement(db, product_id, warehouse_id, delta, reason, key):
    item = InventoryMovement(product_id=product_id, warehouse_id=warehouse_id, delta=delta, reason=reason, idempotency_key=key)
    db.add(item)
    db.flush()
    return item

def _existing(db: Session, key: str):
    return db.scalar(select(InventoryMovement).where(InventoryMovement.idempotency_key == key))

def _lock(db: Session, product_id: int, warehouse_id: int, create=True):
    row = db.scalar(select(Inventory).where(Inventory.product_id == product_id, Inventory.warehouse_id == warehouse_id).with_for_update())
    if row is None and create:
        row = Inventory(product_id=product_id, warehouse_id=warehouse_id, quantity=0, reserved=0, version=1)
        db.add(row); db.flush()
        row = db.scalar(select(Inventory).where(Inventory.id == row.id).with_for_update())
    if row is None: raise HTTPException(404, "Inventory record not found")
    return row

def _commit(db):
    try: db.commit()
    except Exception:
        db.rollback(); raise

def adjust(db: Session, product_id: int, warehouse_id: int, delta: int, reason: str, idempotency_key: str | None):
    if idempotency_key:
        existing = db.execute(
            select(InventoryMovement).where(InventoryMovement.idempotency_key == idempotency_key)
        ).scalar_one_or_none()
        if existing:
            return existing

    inv = db.execute(
        select(Inventory).where(
            Inventory.product_id == product_id,
            Inventory.warehouse_id == warehouse_id
        ).with_for_update()
    ).scalar_one_or_none()

    if inv is None:
        inv = Inventory(product_id=product_id, warehouse_id=warehouse_id, quantity=0, reserved=0)
        db.add(inv)
        db.flush()

    new_qty = inv.quantity + delta
    if new_qty < 0 or new_qty < inv.reserved:
        raise HTTPException(409, "insufficient stock")

    inv.quantity = new_qty
    inv.version += 1
    inv.updated_at = datetime.utcnow()

    mv = InventoryMovement(
        product_id=product_id,
        warehouse_id=warehouse_id,
        delta=delta,
        reason=reason,
        idempotency_key=idempotency_key
    )
    db.add(mv)
    db.commit()
    db.refresh(mv)
    return mv


def reserve(db: Session, product_id: int, warehouse_id: int, qty: int, key: str):
    old = _existing(db, key)
    if old: return old
    row = _lock(db, product_id, warehouse_id)
    if row.quantity - row.reserved < qty: raise HTTPException(409, "Insufficient available stock")
    row.reserved += qty; row.version += 1
    movement = _movement(db, product_id, warehouse_id, 0, "reserve", key)
    _commit(db); return movement

def release(db: Session, product_id: int, warehouse_id: int, qty: int, key: str):
    old = _existing(db, key)
    if old: return old
    row = _lock(db, product_id, warehouse_id)
    if row.reserved < qty: raise HTTPException(409, "Cannot release more than reserved")
    row.reserved -= qty; row.version += 1
    movement = _movement(db, product_id, warehouse_id, 0, "release", key)
    _commit(db); return movement

def transfer(db: Session, product_id: int, source_id: int, target_id: int, qty: int, key: str):
    old = _existing(db, key)
    if old: return old
    if source_id == target_id: raise HTTPException(422, "Source and destination must differ")
    # Deterministic lock order prevents deadlocks between opposing transfers.
    ids = sorted((source_id, target_id))
    rows = {wid: _lock(db, product_id, wid) for wid in ids}
    source, target = rows[source_id], rows[target_id]
    if source.quantity - source.reserved < qty: raise HTTPException(409, "Insufficient available stock")
    source.quantity -= qty; source.version += 1
    target.quantity += qty; target.version += 1
    # Store the caller's key directly on transfer_out so retries find this row.
    out = _movement(db, product_id, source_id, -qty, "transfer_out", key)
    _movement(db, product_id, target_id, qty, "transfer_in", key + ":in")
    _commit(db); return out
