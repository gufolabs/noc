# ----------------------------------------------------------------------
# Deep copy methods
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from typing import Any


def deep_copy(t: dict[Any, Any]) -> dict[Any, Any]:
    """
    Returns copy of dict `t`, following nested dict structures.
    Args:
        t: Input dictionary
    Returns:
        A recursively copied dictionary.
    """
    r = {}
    for k, v in t.items():
        if isinstance(v, dict):
            r[k] = deep_copy(v)
        else:
            r[k] = v
    return r


def deep_merge(t: dict[Any, Any], d: dict[Any, Any]) -> dict[Any, Any]:
    """
    Merge contents of dicts `t` and `d`, including nested dicts,
    and returns merged dict. Values from `d` override values from `t`

    Args:
        t: Input dict
        d: Input dict
    Returns:
        A merged dictionary, with values from `d` overriding values from `t`.
    """

    def _merge(x: dict[Any, Any], y: dict[Any, Any]) -> None:
        for k, v in y.items():
            if isinstance(v, dict):
                x[k] = x.get(k, {})
                _merge(x[k], v)
            else:
                x[k] = v

    if not isinstance(t, dict) or not isinstance(d, dict):
        msg = "dict required"
        raise ValueError(msg)
    r = deep_copy(t)
    _merge(r, d)
    return r
