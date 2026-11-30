import os

from dotenv import load_dotenv
from fastapi import FastAPI
from sqlalchemy import text
from fastapi.middleware.cors import CORSMiddleware

from app.database import Base, engine
from app.models import entities  # noqa: F401
from app.routers.api import router

load_dotenv()

app = FastAPI(
    title="FinSight API",
    description="Personal financial intelligence API. User-specific analytics and predictions are based on recorded data.",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in os.getenv("FRONTEND_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(",") if origin.strip()],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)

@app.on_event("startup")
def initialize_database() -> None:
    """Create first-run tables and apply safe additive SQLite upgrades."""
    Base.metadata.create_all(bind=engine)
    if engine.dialect.name == "sqlite":
        with engine.begin() as connection:
            columns = {row[1] for row in connection.execute(text("PRAGMA table_info(predictions)"))}
            if columns and "metrics" not in columns:
                connection.execute(text("ALTER TABLE predictions ADD COLUMN metrics TEXT"))


app.include_router(router)


@app.get("/health", tags=["system"])
def health_check() -> dict[str, str]:
    return {"status": "ok", "service": "FinSight API"}
