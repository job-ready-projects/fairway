from typing import Annotated

from fastapi import APIRouter, HTTPException, Query, Response
from sqlalchemy import func, select

from risk_api.api.deps import SessionDep, VesselDep
from risk_api.models import Detention, FlagChange, PortCall, SanctionsHit, Vessel
from risk_api.schemas import (
    DetentionIn,
    DetentionOut,
    FlagChangeIn,
    FlagChangeOut,
    PortCallIn,
    PortCallOut,
    SanctionsHitIn,
    SanctionsHitOut,
    VesselIn,
    VesselOut,
    VesselPatch,
)

router = APIRouter(prefix="/vessels", tags=["vessels"])


def escape_like(text: str) -> str:
    """Make LIKE treat % and _ in user input as literal characters."""
    return text.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


@router.post("", status_code=201, response_model=VesselOut)
def create_vessel(body: VesselIn, session: SessionDep) -> Vessel:
    if session.get(Vessel, body.imo) is not None:
        raise HTTPException(status_code=409, detail=f"vessel {body.imo} already exists")
    vessel = Vessel(**body.model_dump())
    session.add(vessel)
    return vessel


@router.get("", response_model=list[VesselOut])
def list_vessels(
    session: SessionDep,
    response: Response,
    flag: Annotated[str | None, Query(min_length=2, max_length=2)] = None,
    name: Annotated[
        str | None, Query(min_length=2, max_length=120, description="Case-insensitive substring")
    ] = None,
    limit: Annotated[int, Query(ge=1, le=200)] = 50,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> list[Vessel]:
    """Pagination: the `X-Total-Count` header carries the number of matching vessels."""
    conditions = []
    if flag is not None:
        conditions.append(Vessel.flag == flag.upper())
    if name is not None:
        conditions.append(Vessel.name.ilike(f"%{escape_like(name)}%", escape="\\"))
    total = session.scalar(select(func.count()).select_from(Vessel).where(*conditions))
    response.headers["X-Total-Count"] = str(total)
    query = select(Vessel).where(*conditions).order_by(Vessel.imo).limit(limit).offset(offset)
    return list(session.scalars(query))


@router.get("/{imo}", response_model=VesselOut)
def read_vessel(vessel: VesselDep) -> Vessel:
    return vessel


@router.patch("/{imo}", response_model=VesselOut)
def update_vessel(body: VesselPatch, vessel: VesselDep) -> Vessel:
    for key, value in body.model_dump(exclude_unset=True).items():
        setattr(vessel, key, value)
    return vessel


@router.delete("/{imo}", status_code=204)
def delete_vessel(vessel: VesselDep, session: SessionDep) -> None:
    session.delete(vessel)


@router.get("/{imo}/detentions", response_model=list[DetentionOut])
def list_detentions(vessel: VesselDep) -> list[Detention]:
    return sorted(vessel.detentions, key=lambda d: d.detained_on)


@router.get("/{imo}/port-calls", response_model=list[PortCallOut])
def list_port_calls(vessel: VesselDep) -> list[PortCall]:
    return sorted(vessel.port_calls, key=lambda c: c.arrived_on)


@router.get("/{imo}/sanctions-hits", response_model=list[SanctionsHitOut])
def list_sanctions_hits(vessel: VesselDep) -> list[SanctionsHit]:
    return sorted(vessel.sanctions_hits, key=lambda h: h.listed_on)


@router.post("/{imo}/detentions", status_code=201, response_model=DetentionOut)
def add_detention(body: DetentionIn, vessel: VesselDep, session: SessionDep) -> Detention:
    detention = Detention(vessel=vessel, **body.model_dump())
    session.add(detention)
    session.flush()
    return detention


@router.post("/{imo}/port-calls", status_code=201, response_model=PortCallOut)
def add_port_call(body: PortCallIn, vessel: VesselDep, session: SessionDep) -> PortCall:
    call = PortCall(vessel=vessel, **body.model_dump())
    session.add(call)
    session.flush()
    return call


@router.delete("/{imo}/port-calls/{call_id}", status_code=204)
def delete_port_call(call_id: int, vessel: VesselDep, session: SessionDep) -> None:
    """Remove a port call recorded in error."""
    call = session.get(PortCall, call_id)
    if call is None or call.vessel_imo != vessel.imo:
        raise HTTPException(status_code=404, detail=f"port call {call_id} not found")
    session.delete(call)


@router.post("/{imo}/sanctions-hits", status_code=201, response_model=SanctionsHitOut)
def add_sanctions_hit(body: SanctionsHitIn, vessel: VesselDep, session: SessionDep) -> SanctionsHit:
    hit = SanctionsHit(vessel=vessel, **body.model_dump())
    session.add(hit)
    session.flush()
    return hit


@router.get("/{imo}/flag-changes", response_model=list[FlagChangeOut])
def list_flag_changes(vessel: VesselDep) -> list[FlagChange]:
    return sorted(vessel.flag_changes, key=lambda c: c.changed_on)


@router.post("/{imo}/flag-changes", status_code=201, response_model=FlagChangeOut)
def add_flag_change(body: FlagChangeIn, vessel: VesselDep, session: SessionDep) -> FlagChange:
    """Record a re-flagging. Does not change the vessel's current flag."""
    change = FlagChange(vessel=vessel, **body.model_dump())
    session.add(change)
    session.flush()
    return change
