"""FastAPI application entrypoint for xPasses."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes_matches import router as matches_router
from app.api.routes_models import router as models_router
from app.api.schemas import HealthResponse
from app.config import APP_DESCRIPTION, APP_TITLE, APP_VERSION, CORS_ORIGINS


def create_app() -> FastAPI:
    """Construct and configure the FastAPI application instance."""
    application = FastAPI(
        title=APP_TITLE,
        description=APP_DESCRIPTION,
        version=APP_VERSION,
        docs_url="/docs",
        redoc_url="/redoc",
    )

    application.add_middleware(
        CORSMiddleware,
        allow_origins=CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @application.get("/api/health", response_model=HealthResponse, tags=["System"])
    def health_check() -> HealthResponse:
        """Health check endpoint."""
        return HealthResponse(version=APP_VERSION)

    application.include_router(matches_router)
    application.include_router(models_router)
    return application


app = create_app()
