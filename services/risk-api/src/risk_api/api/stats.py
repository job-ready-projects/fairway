from collections import Counter
from datetime import date
from typing import Annotated

from fastapi import APIRouter, Query
from sqlalchemy import select

from risk_api.api.deps import SessionDep, TodayDep
from risk_api.models import Vessel
from risk_api.rules.scoring import RiskBand
from risk_api.services.scoring import score_for

router = APIRouter(prefix="/stats", tags=["stats"])


@router.get("/bands")
def band_counts(
    session: SessionDep,
    today: TodayDep,
    as_of: Annotated[date | None, Query()] = None,
) -> dict[str, int]:
    """How many vessels fall in each risk band. Every band is present, lowest first."""
    day = as_of or today
    counts = Counter(score_for(v, day).band.value for v in session.scalars(select(Vessel)))
    return {band.value: counts[band.value] for band in RiskBand}
