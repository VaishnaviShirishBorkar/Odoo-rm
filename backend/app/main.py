import logging
import os
import re
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import text

from app.config import get_settings
from app.database import engine, Base
from app import models  # noqa: F401
from app.routers import auth, users, expenses, approvals, admin, ocr

settings = get_settings()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

LOCAL_ORIGIN_PATTERN = re.compile(r"^https?://(localhost|127\.0\.0\.1)(:\d+)?$")


def build_cors_headers(origin: str | None) -> dict[str, str]:
    if origin and LOCAL_ORIGIN_PATTERN.match(origin):
        return {
            "Access-Control-Allow-Origin": origin,
            "Access-Control-Allow-Credentials": "true",
            "Vary": "Origin",
        }
    return {}


def ensure_schema_compatibility() -> None:
    """Apply small additive schema fixes for existing databases."""
    statements = [
        """
        ALTER TABLE users
        ADD COLUMN IF NOT EXISTS manager_id UUID NULL REFERENCES users(id)
        """,
        """
        ALTER TABLE approval_steps
        ADD COLUMN IF NOT EXISTS source VARCHAR(20) NOT NULL DEFAULT 'rule'
        """,
        """
        UPDATE approval_steps
        SET source = 'rule'
        WHERE source IS NULL
        """,
    ]

    with engine.begin() as connection:
        for statement in statements:
            connection.execute(text(statement))


def create_app() -> FastAPI:
    app = FastAPI(
        title="Reimbursement Management System",
        description="Multi-tenant expense reimbursement platform",
        version="1.0.0"
    )

    # ✅ IMPORTANT: use clean origins (no duplicates needed)
    origins = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ]

    # ✅ CORS middleware (KEEP THIS AT TOP)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_origin_regex=r"^https?://(localhost|127\.0\.0\.1)(:\d+)?$",
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # ✅ TEST ROUTE (VERY IMPORTANT FOR DEBUGGING)
    @app.post("/api/test")
    async def test():
        return {"message": "CORS working"}

    # Mount static files
    upload_dir = settings.UPLOAD_DIR
    os.makedirs(upload_dir, exist_ok=True)
    app.mount("/uploads", StaticFiles(directory=upload_dir), name="uploads")

    # Register routers (prefixes already defined inside each router)
    app.include_router(auth.router)
    app.include_router(users.router)
    app.include_router(expenses.router)
    app.include_router(approvals.router)
    app.include_router(admin.router)
    app.include_router(ocr.router)

    @app.on_event("startup")
    async def startup():
        logger.info("Initializing database metadata...")
        try:
            ensure_schema_compatibility()
            Base.metadata.create_all(bind=engine)
            logger.info("Database tables verified successfully")
        except Exception:
            logger.exception("Database initialization failed during startup")

    @app.exception_handler(Exception)
    async def global_exception_handler(request: Request, exc: Exception):
        logger.error(f"Unhandled error: {exc}", exc_info=True)
        return JSONResponse(
            status_code=500,
            content={"detail": "Internal server error"},
            headers=build_cors_headers(request.headers.get("origin")),
        )

    @app.get("/api/health")
    def health_check():
        return {"status": "healthy", "version": "1.0.0"}

    return app


app = create_app()
