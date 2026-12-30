import os
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

class Base(DeclarativeBase):
    pass

raw_url = os.getenv("DATABASE_URL", "sqlite:///./inventory.db")
needs_ssl = "sslmode=require" in raw_url or "neon.tech" in raw_url
if raw_url.startswith("postgres://"):
    raw_url = "postgresql+pg8000://" + raw_url[len("postgres://"):]
    raw_url = raw_url.replace("?sslmode=require", "")
elif raw_url.startswith("postgresql://"):
    raw_url = raw_url.replace("postgresql://", "postgresql+pg8000://", 1)
    raw_url = raw_url.replace("?sslmode=require", "")
if raw_url.startswith("sqlite"):
    connect_args = {"check_same_thread": False}
elif needs_ssl:
    connect_args = {"ssl_context": True}
else:
    connect_args = {}
engine = create_engine(raw_url, pool_pre_ping=True, connect_args=connect_args)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
