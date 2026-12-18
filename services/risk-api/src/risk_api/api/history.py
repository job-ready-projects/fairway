from datetime import date, timedelta
from typing import Annotated

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel

from risk_api.api.deps import VesselDep
from risk_api.rules.scoring import RiskBand, score_vessel
from risk_api.services.scoring import snapshot_of

router = APIRouter(prefix="/vessels", tags=["risk"])

MAX_MONTHS = 36


class ScorePoint(BaseModel):
    as_of: date
    score: int
    band: RiskBand


def month_end(year: int, month: int) -> date:
    first_of_next = date(year + 1, 1, 1) if month == 12 else date(year, month + 1, 1)
    return first_of_next - timedelta(days=1)


def month_ends(start: date, end: date) -> list[date]:
    """Every month-end date d with start <= d <= end."""
    ends = []
    year, month = start.year, start.month
    while (year, month) <= (end.year, end.month):
        day = month_end(year, month)
        if start <= day <= end:
            ends.append(day)
        year, month = (year + 1, 1) if month == 12 else (year, month + 1)
    return ends


@router.get("/{imo}/risk-score/history", response_model=list[ScorePoint])
def read_risk_score_history(
    vessel: VesselDep,
    start: Annotated[date, Query(description="First day of the period (inclusive)")],
    end: Annotated[date, Query(description="Last day of the period (inclusive)")],
) -> list[ScorePoint]:
    """The vessel's score at each month end in the period, oldest first."""
    if start > end:
        raise HTTPException(status_code=422, detail="start is after end")
    months = (end.year - start.year) * 12 + end.month - start.month + 1
    if months > MAX_MONTHS:
        raise HTTPException(status_code=422, detail=f"period longer than {MAX_MONTHS} months")
    days = month_ends(start, end)
    snapshot = snapshot_of(vessel)
    points = []
    for day in days:
        result = score_vessel(snapshot, day)
        points.append(ScorePoint(as_of=day, score=result.score, band=result.band))
    return points
