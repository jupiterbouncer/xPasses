"""Tactical match analysis routes."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import JSONResponse

from app.api.routes_matches import _resolve_team_name
from app.api.schemas import ModelNotImplementedResponse, PossessionValueResponse, SequenceClusteringResponse, SimulationResponse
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


@router.get("/simulation", response_model=SimulationResponse)
def simulate_possession(match_id: int, team: str, start_col: int | None = Query(None, ge=0, le=7),
                        start_row: int | None = Query(None, ge=0, le=7)) -> SimulationResponse:
    if (start_col is None) != (start_row is None):
        raise HTTPException(422, "Provide both start_col and start_row to select a zone.")
    try:
        passes, _ = get_match_passes_and_meta(match_id)
    except StatsBombClientError as exc:
        raise HTTPException(502, str(exc)) from exc
    team = _resolve_team_name(team, {p.team for p in passes})
    model = PossessionSimulationModel().fit([p for p in passes if p.team == team])
    zone = (start_col, start_row) if start_col is not None else None
    return SimulationResponse(match_id=match_id, team=team, **model.simulate(start_zone=zone))


@router.api_route("/simulation", methods=["POST"], status_code=501,
                  response_model=ModelNotImplementedResponse)
def simulation() -> JSONResponse:
    model = PossessionSimulationModel()
    payload = ModelNotImplementedResponse(model=model.name, phase=model.phase,
                                          detail=model.description, planned_capabilities=list(model.planned_capabilities))
    return JSONResponse(status_code=501, content=payload.model_dump())
