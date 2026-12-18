from datetime import date
from typing import Annotated

from fastapi import APIRouter, Query

from risk_api.api.deps import TodayDep, VesselDep
from risk_api.schemas import RiskScoreOut
from risk_api.services.scoring import score_for, to_response

router = APIRouter(prefix="/vessels", tags=["risk"])


@router.get("/{imo}/risk-score", response_model=RiskScoreOut)
def read_risk_score(
    vessel: VesselDep,
    today: TodayDep,
    as_of: Annotated[
        date | None, Query(description="Score as of this date. Defaults to today (UTC).")
    ] = None,
    include_zero: Annotated[
        bool, Query(description="Include factors that contributed no points.")
    ] = True,
) -> RiskScoreOut:
    day = as_of or today
    return to_response(vessel.imo, score_for(vessel, day), include_zero=include_zero)
