from collections import Counter
from datetime import UTC, date, datetime
from typing import Annotated

from fastapi import APIRouter, Query
from sqlalchemy import select

from risk_api.api.deps import SessionDep
from risk_api.api.scores import snapshot_of
from risk_api.models import Vessel
from risk_api.rules.scoring import RiskBand, score_vessel

router = APIRouter(prefix="/stats", tags=["stats"])


@router.get("/bands")
def band_counts(
    session: SessionDep,
    as_of: Annotated[date | None, Query()] = None,
) -> dict[str, int]:
    """How many vessels fall in each risk band. Every band is present, lowest first."""
    day = as_of or datetime.now(UTC).date()
    counts = Counter(
        score_vessel(snapshot_of(v), day).band.value for v in session.scalars(select(Vessel))
    )
    return {band.value: counts[band.value] for band in RiskBand}
