from datetime import UTC, date, datetime
from typing import Annotated

from fastapi import APIRouter, Query

from risk_api.api.deps import VesselDep
from risk_api.schemas import RiskScoreOut
from risk_api.services.scoring import score_for, to_response

router = APIRouter(prefix="/vessels", tags=["risk"])


@router.get("/{imo}/risk-score", response_model=RiskScoreOut)
def read_risk_score(
    vessel: VesselDep,
    as_of: Annotated[
        date | None, Query(description="Score as of this date. Defaults to today (UTC).")
    ] = None,
    include_zero: Annotated[
        bool, Query(description="Include factors that contributed no points.")
    ] = True,
) -> RiskScoreOut:
    day = as_of or datetime.now(UTC).date()
    return to_response(vessel.imo, score_for(vessel, day), include_zero=include_zero)
