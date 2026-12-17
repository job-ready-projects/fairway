"""Vessel risk scoring.

The score is the sum of five independent factors, capped at 100. Each factor
reports its own points and a short reason so a caller can explain the result.
Everything is a function of the snapshot and the `as_of` date: the same inputs
always give the same score.
"""

from dataclasses import dataclass, field
from datetime import date, timedelta
from enum import StrEnum

from risk_api.rules.flags import FlagList, classify_flag
from risk_api.rules.ports import is_high_risk_port

DETENTION_WINDOW = timedelta(days=3 * 365)
PORT_CALL_WINDOW = timedelta(days=365)
FLAG_CHANGE_WINDOW = timedelta(days=2 * 365)

FLAG_POINTS = {
    FlagList.WHITE: 0,
    FlagList.GREY: 12,
    FlagList.UNKNOWN: 15,
    FlagList.BLACK: 25,
}
POINTS_PER_DETENTION = 10
DETENTION_CAP = 25
POINTS_PER_HIGH_RISK_CALL = 3
PORT_CALL_CAP = 15
SANCTIONS_POINTS = 40
FLAG_HOPPING_CHANGES = 2
FLAG_HOPPING_POINTS = 10
MAX_SCORE = 100


class RiskBand(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass(frozen=True)
class SanctionsRecord:
    listed_on: date
    delisted_on: date | None = None

    def active_on(self, day: date) -> bool:
        if self.listed_on > day:
            return False
        return self.delisted_on is None or self.delisted_on > day


@dataclass(frozen=True)
class VesselSnapshot:
    """Everything the rules need to know about one vessel."""

    flag: str
    built_year: int
    detention_dates: tuple[date, ...] = ()
    port_calls: tuple[tuple[str, date], ...] = ()  # (UN/LOCODE, arrival date)
    sanctions: tuple[SanctionsRecord, ...] = ()
    flag_change_dates: tuple[date, ...] = ()


@dataclass(frozen=True)
class Factor:
    name: str
    points: int
    reason: str


@dataclass(frozen=True)
class RiskScore:
    score: int
    band: RiskBand
    as_of: date
    factors: tuple[Factor, ...] = field(default_factory=tuple)


def flag_factor(flag: str) -> Factor:
    listing = classify_flag(flag)
    return Factor(
        "flag_state", FLAG_POINTS[listing], f"flag {flag.upper()} is {listing.value}-listed"
    )


def age_factor(built_year: int, as_of: date) -> Factor:
    age = max(0, as_of.year - built_year)
    if age < 5:
        points = 0
    elif age < 15:
        points = 5
    elif age < 25:
        points = 12
    else:
        points = 20
    return Factor("age", points, f"vessel is {age} years old")


def detention_factor(detention_dates: tuple[date, ...], as_of: date) -> Factor:
    cutoff = as_of - DETENTION_WINDOW
    recent = sum(1 for d in detention_dates if cutoff <= d <= as_of)
    points = min(DETENTION_CAP, recent * POINTS_PER_DETENTION)
    return Factor("detentions", points, f"{recent} detention(s) in the last 36 months")


def port_call_factor(port_calls: tuple[tuple[str, date], ...], as_of: date) -> Factor:
    cutoff = as_of - PORT_CALL_WINDOW
    risky = sum(
        1
        for locode, arrived in port_calls
        if cutoff <= arrived <= as_of and is_high_risk_port(locode)
    )
    points = min(PORT_CALL_CAP, risky * POINTS_PER_HIGH_RISK_CALL)
    return Factor("port_calls", points, f"{risky} high-risk port call(s) in the last 12 months")


def sanctions_factor(sanctions: tuple[SanctionsRecord, ...], as_of: date) -> Factor:
    active = sum(1 for s in sanctions if s.active_on(as_of))
    points = SANCTIONS_POINTS if active else 0
    return Factor("sanctions", points, f"{active} active sanctions listing(s)")


def flag_change_factor(flag_change_dates: tuple[date, ...], as_of: date) -> Factor:
    """Re-flagging repeatedly in a short time ("flag hopping") is a known evasion pattern."""
    cutoff = as_of - FLAG_CHANGE_WINDOW
    recent = sum(1 for d in flag_change_dates if cutoff <= d <= as_of)
    points = FLAG_HOPPING_POINTS if recent >= FLAG_HOPPING_CHANGES else 0
    return Factor("flag_changes", points, f"{recent} flag change(s) in the last 24 months")


def band_for(score: int, *, sanctioned: bool) -> RiskBand:
    """An active sanctions listing is always critical, whatever the total."""
    if sanctioned or score >= 75:
        return RiskBand.CRITICAL
    if score >= 50:
        return RiskBand.HIGH
    if score >= 25:
        return RiskBand.MEDIUM
    return RiskBand.LOW


def score_vessel(vessel: VesselSnapshot, as_of: date) -> RiskScore:
    sanctions = sanctions_factor(vessel.sanctions, as_of)
    factors = (
        flag_factor(vessel.flag),
        age_factor(vessel.built_year, as_of),
        detention_factor(vessel.detention_dates, as_of),
        port_call_factor(vessel.port_calls, as_of),
        flag_change_factor(vessel.flag_change_dates, as_of),
        sanctions,
    )
    total = min(MAX_SCORE, sum(f.points for f in factors))
    return RiskScore(
        score=total,
        band=band_for(total, sanctioned=sanctions.points > 0),
        as_of=as_of,
        factors=factors,
    )
