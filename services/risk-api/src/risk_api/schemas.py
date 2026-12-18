from datetime import date
from typing import Annotated, Self

from pydantic import AfterValidator, BaseModel, ConfigDict, Field, model_validator

from risk_api.rules.imo import is_valid_imo
from risk_api.rules.scoring import RiskBand


def _check_imo(value: int) -> int:
    if not is_valid_imo(value):
        raise ValueError("not a valid IMO number")
    return value


def _upper(value: str) -> str:
    return value.strip().upper()


Imo = Annotated[int, AfterValidator(_check_imo)]
FlagCode = Annotated[str, AfterValidator(_upper), Field(pattern=r"^[A-Za-z]{2}$")]
Locode = Annotated[str, AfterValidator(_upper), Field(pattern=r"^[A-Za-z]{2}[A-Za-z0-9]{3}$")]


class _Out(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class VesselIn(BaseModel):
    imo: Imo
    name: str = Field(min_length=1, max_length=120)
    flag: FlagCode
    built_year: int = Field(ge=1900, le=2100)


class VesselPatch(BaseModel):
    """Partial update. A field may be left out, but not set to null."""

    name: str | None = Field(default=None, min_length=1, max_length=120)
    flag: FlagCode | None = None
    built_year: int | None = Field(default=None, ge=1900, le=2100)

    @model_validator(mode="before")
    @classmethod
    def _reject_nulls(cls, data: object) -> object:
        if isinstance(data, dict):
            nulls = sorted(k for k, v in data.items() if v is None)
            if nulls:
                raise ValueError(f"fields cannot be null: {', '.join(nulls)}")
        return data


class VesselOut(_Out):
    imo: int
    name: str
    flag: str
    built_year: int


class DetentionIn(BaseModel):
    detained_on: date
    port: Locode
    reason: str = Field(min_length=1, max_length=500)


class DetentionOut(_Out):
    id: int
    detained_on: date
    port: str
    reason: str


class PortCallIn(BaseModel):
    port: Locode
    arrived_on: date
    departed_on: date | None = None

    @model_validator(mode="after")
    def _departure_not_before_arrival(self) -> Self:
        if self.departed_on is not None and self.departed_on < self.arrived_on:
            raise ValueError("departed_on is before arrived_on")
        return self


class PortCallOut(_Out):
    id: int
    port: str
    arrived_on: date
    departed_on: date | None


KNOWN_SANCTIONS_LISTS = ("OFAC SDN", "EU", "UK OFSI", "UN")


_CANONICAL_LISTS = {name.casefold(): name for name in KNOWN_SANCTIONS_LISTS}


def _known_list(value: str) -> str:
    """Match list names case-insensitively and store the canonical spelling."""
    canonical = _CANONICAL_LISTS.get(" ".join(value.split()).casefold())
    if canonical is None:
        raise ValueError(
            f"unknown sanctions list; expected one of {', '.join(KNOWN_SANCTIONS_LISTS)}"
        )
    return canonical


SanctionsList = Annotated[str, AfterValidator(_known_list)]


class SanctionsHitIn(BaseModel):
    list_name: SanctionsList
    listed_on: date
    delisted_on: date | None = None

    @model_validator(mode="after")
    def _delisting_not_before_listing(self) -> Self:
        if self.delisted_on is not None and self.delisted_on < self.listed_on:
            raise ValueError("delisted_on is before listed_on")
        return self


class SanctionsHitOut(_Out):
    id: int
    list_name: str
    listed_on: date
    delisted_on: date | None


class FlagChangeIn(BaseModel):
    changed_on: date
    from_flag: FlagCode
    to_flag: FlagCode


class FlagChangeOut(_Out):
    id: int
    changed_on: date
    from_flag: str
    to_flag: str


class FactorOut(_Out):
    name: str
    points: int
    reason: str


class RiskScoreOut(_Out):
    imo: int
    score: int
    band: RiskBand
    as_of: date
    factors: list[FactorOut]


class FlagOut(BaseModel):
    flag: str
    listing: str


class PortOut(BaseModel):
    locode: str
    high_risk: bool
