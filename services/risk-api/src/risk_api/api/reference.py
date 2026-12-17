from fastapi import APIRouter

from risk_api.rules.flags import classify_flag
from risk_api.schemas import FlagCode, FlagOut

router = APIRouter(prefix="/reference", tags=["reference"])


@router.get("/flags/{flag}", response_model=FlagOut)
def read_flag(flag: FlagCode) -> FlagOut:
    return FlagOut(flag=flag, listing=classify_flag(flag).value)
