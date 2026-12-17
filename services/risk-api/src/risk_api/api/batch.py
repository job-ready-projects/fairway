from datetime import UTC, date, datetime

from fastapi import APIRouter
from pydantic import BaseModel, Field

from risk_api.api.deps import SessionDep
from risk_api.models import Vessel
from risk_api.schemas import RiskScoreOut
from risk_api.services.scoring import score_for, to_response

router = APIRouter(tags=["risk"])

MAX_BATCH = 100


class BatchScoreIn(BaseModel):
    imos: list[int] = Field(min_length=1, max_length=MAX_BATCH)
    as_of: date | None = None


class BatchScoreOut(BaseModel):
    scores: list[RiskScoreOut]
    not_found: list[int]


@router.post("/risk-scores/batch", response_model=BatchScoreOut)
def batch_risk_scores(body: BatchScoreIn, session: SessionDep) -> BatchScoreOut:
    """Score many vessels in one call. Results keep the order of the request.

    Each IMO is scored once, at its first position, however often it is repeated.
    """
    day = body.as_of or datetime.now(UTC).date()
    scores: list[RiskScoreOut] = []
    not_found: list[int] = []
    for imo in dict.fromkeys(body.imos):
        vessel = session.get(Vessel, imo)
        if vessel is None:
            not_found.append(imo)
            continue
        scores.append(to_response(imo, score_for(vessel, day)))
    return BatchScoreOut(scores=scores, not_found=not_found)
