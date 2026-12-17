from fastapi import APIRouter

from risk_api.rules.flags import classify_flag
from risk_api.rules.ports import HIGH_RISK_PORTS, is_high_risk_port
from risk_api.schemas import FlagCode, FlagOut, Locode, PortOut

router = APIRouter(prefix="/reference", tags=["reference"])


@router.get("/flags/{flag}", response_model=FlagOut)
def read_flag(flag: FlagCode) -> FlagOut:
    return FlagOut(flag=flag, listing=classify_flag(flag).value)


@router.get("/ports/high-risk", response_model=list[str])
def list_high_risk_ports() -> list[str]:
    return sorted(HIGH_RISK_PORTS)


@router.get("/ports/{locode}", response_model=PortOut)
def read_port(locode: Locode) -> PortOut:
    return PortOut(locode=locode, high_risk=is_high_risk_port(locode))
