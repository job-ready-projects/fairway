"""Vessel risk scoring.

The score is the sum of independent factors, capped at `policy.max_score`. Each
factor reports its own points and a short reason so a caller can explain the
result. Everything is a function of the snapshot, the `as_of` date and the
policy: the same inputs always give the same score.
"""

from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import date, timedelta
from enum import StrEnum
from types import MappingProxyType

from risk_api.rules.flags import FlagList, classify_flag
from risk_api.rules.ports import is_high_risk_port


class RiskBand(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass(frozen=True)
class ScoringPolicy:
    """Every weight, window and threshold the rules use, in one reviewable place."""

    flag_points: Mapping[FlagList, int] = field(
        default_factory=lambda: MappingProxyType(
            {FlagList.WHITE: 0, FlagList.GREY: 12, FlagList.UNKNOWN: 15, FlagList.BLACK: 25}
        )
    )
    # (minimum age in years, points), checked from the oldest band down.
    age_bands: tuple[tuple[int, int], ...] = ((25, 20), (15, 12), (5, 5), (0, 0))
    detention_window: timedelta = timedelta(days=3 * 365)
    points_per_detention: int = 10
    detention_cap: int = 25
    port_call_window: timedelta = timedelta(days=365)
    points_per_high_risk_call: int = 3
    port_call_cap: int = 15
    flag_change_window: timedelta = timedelta(days=2 * 365)
    flag_hopping_changes: int = 2
    flag_hopping_points: int = 10
    sanctions_points: int = 40
    max_score: int = 100
    # (minimum score, band), checked from the highest band down.
    band_thresholds: tuple[tuple[int, RiskBand], ...] = (
        (75, RiskBand.CRITICAL),
        (50, RiskBand.HIGH),
        (25, RiskBand.MEDIUM),
        (0, RiskBand.LOW),
    )


DEFAULT_POLICY = ScoringPolicy()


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


def flag_factor(flag: str, *, policy: ScoringPolicy = DEFAULT_POLICY) -> Factor:
    listing = classify_flag(flag)
    return Factor(
        "flag_state", policy.flag_points[listing], f"flag {flag.upper()} is {listing.value}-listed"
    )


def age_factor(built_year: int, as_of: date, *, policy: ScoringPolicy = DEFAULT_POLICY) -> Factor:
    age = max(0, as_of.year - built_year)
    points = next((p for min_age, p in policy.age_bands if age >= min_age), 0)
    return Factor("age", points, f"vessel is {age} years old")


def detention_factor(
    detention_dates: tuple[date, ...], as_of: date, *, policy: ScoringPolicy = DEFAULT_POLICY
) -> Factor:
    cutoff = as_of - policy.detention_window
    recent = sum(1 for d in detention_dates if cutoff <= d <= as_of)
    points = min(policy.detention_cap, recent * policy.points_per_detention)
    return Factor("detentions", points, f"{recent} detention(s) in the last 36 months")


def port_call_factor(
    port_calls: tuple[tuple[str, date], ...],
    as_of: date,
    *,
    policy: ScoringPolicy = DEFAULT_POLICY,
) -> Factor:
    cutoff = as_of - policy.port_call_window
    risky = sum(
        1
        for locode, arrived in port_calls
        if cutoff <= arrived <= as_of and is_high_risk_port(locode)
    )
    points = min(policy.port_call_cap, risky * policy.points_per_high_risk_call)
    return Factor("port_calls", points, f"{risky} high-risk port call(s) in the last 12 months")


def sanctions_factor(
    sanctions: tuple[SanctionsRecord, ...], as_of: date, *, policy: ScoringPolicy = DEFAULT_POLICY
) -> Factor:
    active = sum(1 for s in sanctions if s.active_on(as_of))
    points = policy.sanctions_points if active else 0
    return Factor("sanctions", points, f"{active} active sanctions listing(s)")


def flag_change_factor(
    flag_change_dates: tuple[date, ...], as_of: date, *, policy: ScoringPolicy = DEFAULT_POLICY
) -> Factor:
    """Re-flagging repeatedly in a short time ("flag hopping") is a known evasion pattern."""
    cutoff = as_of - policy.flag_change_window
    recent = sum(1 for d in flag_change_dates if cutoff <= d <= as_of)
    points = policy.flag_hopping_points if recent >= policy.flag_hopping_changes else 0
    return Factor("flag_changes", points, f"{recent} flag change(s) in the last 24 months")


def band_for(score: int, *, sanctioned: bool, policy: ScoringPolicy = DEFAULT_POLICY) -> RiskBand:
    """An active sanctions listing is always critical, whatever the total."""
    if sanctioned:
        return RiskBand.CRITICAL
    return next(
        (band for minimum, band in policy.band_thresholds if score >= minimum), RiskBand.LOW
    )


def score_vessel(
    vessel: VesselSnapshot, as_of: date, policy: ScoringPolicy = DEFAULT_POLICY
) -> RiskScore:
    sanctions = sanctions_factor(vessel.sanctions, as_of, policy=policy)
    factors = (
        flag_factor(vessel.flag, policy=policy),
        age_factor(vessel.built_year, as_of, policy=policy),
        detention_factor(vessel.detention_dates, as_of, policy=policy),
        port_call_factor(vessel.port_calls, as_of, policy=policy),
        flag_change_factor(vessel.flag_change_dates, as_of, policy=policy),
        sanctions,
    )
    total = min(policy.max_score, sum(f.points for f in factors))
    return RiskScore(
        score=total,
        band=band_for(
            total, sanctioned=any(s.active_on(as_of) for s in vessel.sanctions), policy=policy
        ),
        as_of=as_of,
        factors=factors,
    )
