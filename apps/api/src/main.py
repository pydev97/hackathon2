"""FastAPI application entrypoint."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.api.exception_handlers import register_exception_handlers
from src.api.middleware.request_id import RequestIDMiddleware
from src.api.routes import auth, health, kitchen, menus, orders, reports
from src.core.config import get_settings
from src.core.lifespan import lifespan
from src.core.logging import setup_logging

setup_logging()
settings = get_settings()

app = FastAPI(
    title="my-awesome-app",
    version="0.1.0",
    lifespan=lifespan,
    docs_url="/docs" if settings.debug else None,
    redoc_url="/redoc" if settings.debug else None,
)

# Middleware (order matters: outermost first)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(RequestIDMiddleware)

# Exception handlers
register_exception_handlers(app)

# Routes
app.include_router(health.router, tags=["health"])
app.include_router(auth.router, prefix="/api/v1/auth", tags=["auth"])
app.include_router(menus.router, prefix="/api/v1/menus", tags=["menus"])
app.include_router(orders.router, prefix="/api/v1/orders", tags=["orders"])
app.include_router(kitchen.router, prefix="/api/v1/kitchen", tags=["kitchen"])
app.include_router(reports.router, prefix="/api/v1/reports", tags=["reports"])
