"""IMO ship identification number validation."""


def is_valid_imo(imo: int) -> bool:
    """An IMO number has seven digits; the last is a check digit.

    The check digit is the last digit of the sum of the first six digits
    multiplied by 7, 6, 5, 4, 3 and 2 respectively.
    """
    if not 1_000_000 <= imo <= 9_999_999:
        return False
    digits = [int(c) for c in str(imo)]
    total = sum(d * w for d, w in zip(digits[:6], range(7, 1, -1), strict=True))
    return total % 10 == digits[6]
