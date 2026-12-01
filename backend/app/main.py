import os
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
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


@app.middleware("http")
async def normalize_vercel_api_path(request: Request, call_next):
    """Vercel serves this app under /api; keep local and Docker routes compatible."""
    path = request.scope["path"]
    if path == "/api":
        request.scope["path"] = "/"
        request.scope["raw_path"] = b"/"
    elif path.startswith("/api/"):
        request.scope["path"] = path[4:]
        request.scope["raw_path"] = request.scope["path"].encode("utf-8")
    return await call_next(request)


frontend_dist = Path(__file__).resolve().parents[2] / "frontend" / "dist"
@app.get("/health", tags=["system"])
def health_check() -> dict[str, str]:
    return {"status": "ok", "service": "FinSight API"}


if frontend_dist.is_dir():
    # Register the SPA fallback last so API and health routes keep precedence.
    app.mount("/", StaticFiles(directory=str(frontend_dist), html=True), name="frontend")
