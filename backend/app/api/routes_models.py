"""API placeholder routes for Phase 2+ modelling modules."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse

from app.api.schemas import ModelNotImplementedResponse
from app.models import MODEL_REGISTRY

router = APIRouter(prefix="/api/models", tags=["Future Tactical Models"])


@router.api_route(
    "/{model_name}",
    methods=["GET", "POST"],
    response_model=ModelNotImplementedResponse,
    responses={
        501: {
            "model": ModelNotImplementedResponse,
            "description": "Model interface exists, implementation scheduled for Phase 2+.",
        },
        404: {"description": "Unknown tactical model name."},
    },
    summary="Placeholder endpoint for future tactical models (returns 501)",
)
def model_placeholder(model_name: str) -> JSONResponse:
    """Return HTTP 501 with model roadmap metadata for registered future models."""
    model_cls = MODEL_REGISTRY.get(model_name)
    if model_cls is None:
        available = ", ".join(sorted(MODEL_REGISTRY.keys()))
        raise HTTPException(
            status_code=404,
            detail=f"Unknown model '{model_name}'. Registered future models: {available}.",
        )

    instance = model_cls()
    payload = ModelNotImplementedResponse(
        model=instance.name,
        phase=instance.phase,
        detail=(
            f"'{instance.name}' is scheduled for {instance.phase} and is not implemented yet. "
            f"{instance.description}"
        ),
        planned_capabilities=list(instance.planned_capabilities),
    )
    return JSONResponse(status_code=501, content=payload.model_dump())
