import os
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI
from sqlalchemy import create_engine, text

DATABASE_URL = os.environ["DATABASE_URL"]
engine = create_engine(DATABASE_URL, pool_pre_ping=True)

@asynccontextmanager
async def lifespan(app: FastAPI):
    for attempts in range(30):
        try:
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            print("Connected to database", flush=True)
            break
        except Exception as e:
            print(f"DB not ready ({attempts +1}/30: {e}", flush=True)
    yield

app = FastAPI(title="CampusBoard API", lifespan=lifespan)

@app.get("/health")
def health():
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return {"status: ok", "db: connected"}
    except Exception as e:
        return {"status": "degraded", "db": str(e)}

@app.get("/api/items")
def list_items():
    with engine.connect() as conn:
        rows: conn.excute(text("SELECT 1 AD id, 'hello' AS name")).mappings().all()
        return [dict(r) for r in rows]
