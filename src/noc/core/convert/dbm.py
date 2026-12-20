# ---------------------------------------------------------------------
# Various conversions
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import math


def dbm2mw(v):
    """Convert power in dBm to power in milliwatts (mW = 10^(dBm/10)).

    Examples:
        dbm2mw(0) -> 1.0
        dbm2mw(10) -> 10.0

    Args:
        v: Power in dBm.

    Returns:
        Power in milliwatts.
    """
    return math.pow(10, v / 10)


def mw2dbm(v):
    """Convert power in milliwatts to power in dBm (dBm = 10 log10 (mW)).

    Non-positive values return ``0.0`` to avoid a math domain error.

    Examples:
        mw2dbm(1) -> 0.0
        mw2dbm(10) -> 10.0
        mw2dbm(-4000) -> 0.0

    Args:
        v: Power in milliwatts.

    Returns:
        Power in dBm.
    """
    if not bool(v) or v < 0:
        return 0.0
    return 10 * math.log10(float(v))
