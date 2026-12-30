import os
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker


class Base(DeclarativeBase):
    pass


def _build_engine():
    raw_url = os.getenv("DATABASE_URL", "sqlite:///./inventory.db")

    if raw_url.startswith("sqlite"):
        return create_engine(
            raw_url,
            pool_pre_ping=True,
            connect_args={"check_same_thread": False},
        )

    parsed = urlparse(raw_url)
    query_pairs = parse_qsl(parsed.query, keep_blank_values=True)
    query_keys = {k.lower() for k, _ in query_pairs}
    host = (parsed.hostname or "").lower()

    # pg8000 talks TLS via ssl_context below. Strip libpq-only query params
    # (sslmode / channel_binding) so pg8000 never receives unsupported args.
    needs_ssl = (
        "sslmode" in query_keys
        or "channel_binding" in query_keys
        or host.endswith("neon.tech")
    )
    clean_query = urlencode(
        [(k, v) for k, v in query_pairs if k.lower() not in {"sslmode", "channel_binding"}]
    )
    clean_url = urlunparse(
        (
            "postgresql+pg8000",
            parsed.netloc,
            parsed.path,
            parsed.params,
            clean_query,
            parsed.fragment,
        )
    )
    connect_args = {"ssl_context": True} if needs_ssl else {}
    return create_engine(clean_url, pool_pre_ping=True, connect_args=connect_args)


engine = _build_engine()
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
