"""FastAPI routers and Pydantic response schemas."""

from app.api.routes_matches import router as matches_router
from app.api.routes_models import router as models_router

__all__ = ["matches_router", "models_router"]
