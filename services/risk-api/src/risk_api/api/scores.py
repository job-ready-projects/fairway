from datetime import UTC, date, datetime
from typing import Annotated

from fastapi import APIRouter, Query

from risk_api.api.deps import VesselDep
from risk_api.models import Vessel
from risk_api.rules.scoring import SanctionsRecord, VesselSnapshot, score_vessel
from risk_api.schemas import FactorOut, RiskScoreOut

router = APIRouter(prefix="/vessels", tags=["risk"])


def snapshot_of(vessel: Vessel) -> VesselSnapshot:
    """Copy what the rules need out of the ORM so scoring stays pure."""
    return VesselSnapshot(
        flag=vessel.flag,
        built_year=vessel.built_year,
        detention_dates=tuple(d.detained_on for d in vessel.detentions),
        port_calls=tuple((c.port, c.arrived_on) for c in vessel.port_calls),
        sanctions=tuple(SanctionsRecord(h.listed_on, h.delisted_on) for h in vessel.sanctions_hits),
        flag_change_dates=tuple(c.changed_on for c in vessel.flag_changes),
    )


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
    result = score_vessel(snapshot_of(vessel), day)
    return RiskScoreOut(
        imo=vessel.imo,
        score=result.score,
        band=result.band,
        as_of=result.as_of,
        factors=[
            FactorOut.model_validate(f) for f in result.factors if include_zero or f.points > 0
        ],
    )
