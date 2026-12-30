from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, Field, ConfigDict

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class ProductCreate(BaseModel):
    sku: str = Field(min_length=1, max_length=80)
    name: str = Field(min_length=1, max_length=200)
    price: Decimal = Field(ge=0)

class ProductOut(ProductCreate):
    id: int
    model_config = ConfigDict(from_attributes=True)

class InventoryAdjust(BaseModel):
    product_id: int
    warehouse_id: int
    # Python int is arbitrary precision; the DB columns are BIGINT.
    delta: int
    idempotency_key: str = Field(min_length=1, max_length=150)
    reason: str = "adjust"

class InventoryReserve(BaseModel):
    product_id: int
    warehouse_id: int
    qty: int = Field(gt=0)
    idempotency_key: str = Field(min_length=1, max_length=150)

class InventoryTransfer(BaseModel):
    product_id: int
    from_warehouse_id: int
    to_warehouse_id: int
    qty: int = Field(gt=0)
    idempotency_key: str = Field(min_length=1, max_length=150)

class InventoryOut(BaseModel):
    product_id: int
    warehouse_id: int
    quantity: int
    reserved: int
    available: int | None = None
    version: int
    model_config = ConfigDict(from_attributes=True)

class MovementOut(BaseModel):
    id: int
    product_id: int
    warehouse_id: int
    delta: int
    reason: str
    idempotency_key: str
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)
