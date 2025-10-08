from __future__ import annotations

from decimal import Decimal, ROUND_HALF_UP

from django.conf import settings


def split_iva_from_gross(amount: int) -> tuple[int, int]:
    """Split a gross amount (IVA included) into net and IVA components."""
    if not amount:
        return 0, 0
    rate = Decimal(str(settings.IVA_RATE))
    bruto = Decimal(amount)
    divisor = Decimal('1') + rate
    neto = (bruto / divisor).quantize(Decimal('1'), rounding=ROUND_HALF_UP)
    iva = bruto - neto
    return int(neto), int(iva)
