"""Flag-state performance lists.

Modelled on the port-state-control idea of white, grey and black lists: flags
whose ships are detained more often than expected land on the grey or black
list. The lists themselves are reference data in `risk_api/reference`.
"""

from enum import StrEnum

from risk_api.reference import load_reference


class FlagList(StrEnum):
    WHITE = "white"
    GREY = "grey"
    BLACK = "black"
    UNKNOWN = "unknown"


def classify_flag(flag: str) -> FlagList:
    code = flag.strip().upper()
    ref = load_reference()
    if code in ref.black_flags:
        return FlagList.BLACK
    if code in ref.grey_flags:
        return FlagList.GREY
    if code in ref.white_flags:
        return FlagList.WHITE
    return FlagList.UNKNOWN
