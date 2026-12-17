"""High-risk ports (UN/LOCODE). The list is reference data in `risk_api/reference`."""

from risk_api.reference import load_reference

HIGH_RISK_PORTS = load_reference().high_risk_ports


def is_high_risk_port(locode: str) -> bool:
    return locode.strip().upper() in HIGH_RISK_PORTS
