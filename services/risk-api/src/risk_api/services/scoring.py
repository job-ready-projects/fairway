"""The one place that turns stored vessel data into a risk score."""

from datetime import date

from risk_api.models import Vessel
from risk_api.rules.scoring import RiskScore, SanctionsRecord, VesselSnapshot, score_vessel
from risk_api.schemas import FactorOut, RiskScoreOut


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


def score_for(vessel: Vessel, as_of: date) -> RiskScore:
    return score_vessel(snapshot_of(vessel), as_of)


def to_response(imo: int, result: RiskScore, *, include_zero: bool = True) -> RiskScoreOut:
    return RiskScoreOut(
        imo=imo,
        score=result.score,
        band=result.band,
        as_of=result.as_of,
        factors=[
            FactorOut.model_validate(f) for f in result.factors if include_zero or f.points > 0
        ],
    )
