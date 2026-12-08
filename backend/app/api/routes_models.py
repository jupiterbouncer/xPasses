"""Match analysis routes and the Phase 3 simulation placeholder."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import JSONResponse

from app.api.routes_matches import _resolve_team_name
from app.api.schemas import ModelNotImplementedResponse, PossessionValueResponse, SequenceClusteringResponse
from app.data.schemas import Pass
from app.data.statsbomb import StatsBombClientError, get_match_passes_and_meta
from app.features.progressive import filter_passes
from app.models.possession_value.model import load_reference_model
from app.models.sequence_clustering.model import SequenceClusteringModel
from app.models.simulation.model import PossessionSimulationModel

router = APIRouter(prefix="/api/models", tags=["Tactical models"])


def match_window(match_id: int, team: str, start_min: int = Query(0, ge=0, le=150),
                 end_min: int = Query(130, ge=0, le=150)) -> tuple[dict, list[Pass]]:
    if start_min > end_min:
        raise HTTPException(400, "start_min must be less than or equal to end_min.")
    try:
        passes, _ = get_match_passes_and_meta(match_id)
    except StatsBombClientError as exc:
        raise HTTPException(502, str(exc)) from exc
    team = _resolve_team_name(team, {p.team for p in passes})
    window = dict(team=team, start_min=start_min, end_min=end_min)
    return dict(match_id=match_id, **window), filter_passes(passes, **window)


Window = Annotated[tuple[dict, list[Pass]], Depends(match_window)]


@router.get("/possession_value", response_model=PossessionValueResponse)
def possession_value(window: Window) -> PossessionValueResponse:
    context, passes = window
    model, sample = load_reference_model()
    return PossessionValueResponse(**context, training_sample=sample, **model.predict(passes))


@router.get("/sequence_clustering", response_model=SequenceClusteringResponse)
def sequence_clustering(window: Window, k: int = Query(4, ge=1, le=20),
                        min_passes: int = Query(3, ge=1)) -> SequenceClusteringResponse:
    context, passes = window
    model = SequenceClusteringModel().fit(passes, k=k, min_passes=min_passes)
    return SequenceClusteringResponse(**context, **model.predict(passes))


@router.api_route("/simulation", methods=["GET", "POST"], status_code=501,
                  response_model=ModelNotImplementedResponse)
def simulation() -> JSONResponse:
    model = PossessionSimulationModel()
    payload = ModelNotImplementedResponse(model=model.name, phase=model.phase,
                                          detail=model.description, planned_capabilities=list(model.planned_capabilities))
    return JSONResponse(status_code=501, content=payload.model_dump())
