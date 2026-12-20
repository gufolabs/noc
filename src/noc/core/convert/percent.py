# ---------------------------------------------------------------------
# Various conversions
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------


def normalize_percent(v):
    """
    Scalar to Percent

    Examples:
        normalize_percent(0.0) -> 0.0
        normalize_percent(-1.0) -> 0.0
        normalize_percent(0.34) -> 0.34
        normalize_percent(103) -> 100.0
    """
    return float(max(0, min(v, 100)))


def normalize_range(v, min_value: float | None = None, max_value: float | None = None):
    """
    Clamp a scalar to the given range

    Examples:
        normalize_range(0.0, 0.0, 100.0) -> 0.0
        normalize_range(-1.0, 0.0, 100.0) -> 0.0
        normalize_range(0.34, 0.0, 1.0) -> 0.34
        normalize_range(103, 0.0, 100.0) -> 100.0
        normalize_range(103, 0.0) -> 103.0
    """
    if min_value is not None:
        v = max(min_value, v)
    if max_value is not None:
        v = min(max_value, v)
    return float(v)
