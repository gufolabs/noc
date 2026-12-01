# ----------------------------------------------------------------------
# Interface sample fixtures
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

"""
Sample value generators for interface returns contracts.

Walks a Parameter tree and builds example payloads:

- `sample()` - a full valid example (all fields)
- `minimal()` - only required no-default fields
- `drop_required()` - minimal data with one required field removed
  (must be rejected by the cleaner)
"""

# Python modules
import enum
import importlib
from typing import Any

OLD_PKG = "tests.interface.old"


def param_base(p):
    """Parameter class module the node belongs to (old fixture or new base)"""
    if p.__module__.startswith(OLD_PKG):
        return importlib.import_module(f"{OLD_PKG}.base")
    # NOC modules
    from noc.sa.interfaces import base

    return base


def instance_of(cls):
    if isinstance(cls, type) and issubclass(cls, enum.Enum):
        return next(iter(cls))
    if cls is dict:
        return {}
    if cls is list:
        return []
    return cls()


def label_sample(p):
    if p.choices:
        return min(p.choices)
    if p.allowed_scopes:
        return f"{min(p.allowed_scopes)}::label"
    if p.default_scope:
        return "label"
    return "scope::label"


def has_dynamic_default(p):
    return p.default is not None and not isinstance(
        p.default, (str, int, float, bool, type(None), list)
    )


def sample(p) -> Any:
    """Build a valid sample value for a Parameter node"""
    b = param_base(p)

    if isinstance(p, b.ORParameter):
        left, right = p.left, p.right
        return sample(right) if isinstance(left, b.NoneParameter) else sample(left)
    if isinstance(p, b.DiscriminatorParameter):
        for cand in ("lambda::1550", "vlan::1", "odu::1", "osc::1", "L::1", "V::1", "O::1"):
            try:
                p.clean(cand)
                return cand
            except Exception:
                continue
        msg = "no valid discriminator sample"
        raise AssertionError(msg)
    if isinstance(p, b.REStringParameter):
        for cand in ("x", "2026-01-01", "1.2.3.4", "a::b", "1.0", "10.0.0.1/24"):
            if p.rx and p.rx.match(cand):
                return cand
        msg = f"no sample matching {p.rx}"
        raise AssertionError(msg)
    if isinstance(p, b.DateTimeParameter):
        return "2026-01-01T00:00:00"
    if isinstance(p, b.MACAddressParameter):
        return "00:11:22:33:44:55"
    if isinstance(p, b.IPv4Parameter):
        return "10.0.0.1"
    if isinstance(p, b.IPv6Parameter):
        return "2001:db8::1"
    if isinstance(p, b.IPv4PrefixParameter):
        return "10.0.0.0/24"
    if isinstance(p, b.IPv6PrefixParameter):
        return "2001:db8::/32"
    if isinstance(p, b.PrefixParameter):
        return "10.0.0.0/24"
    if isinstance(p, b.IPParameter):
        return "10.0.0.1"
    if isinstance(p, b.InterfaceNameParameter):
        return "Gi 1/0/1"
    if isinstance(p, b.RDParameter):
        return "100:1"
    if isinstance(p, b.ASNParameter):
        return 65000
    if isinstance(p, b.OIDParameter):
        return "1.3.6.1.2.1.1"
    if isinstance(p, b.VLANIDMapParameter):
        return "1-100"
    if isinstance(p, b.VLANStackParameter):
        return [1]
    if isinstance(p, b.VLANIDParameter):
        return 1
    if isinstance(p, b.StringParameter):
        if p.choices:
            c = min(p.choices)
            if c in (p.aliases or {}):
                return c
            return c
        return "x"
    if isinstance(p, b.BooleanParameter):
        return False
    if isinstance(p, b.IntEnumParameter):
        return next(iter(p.enum))
    if isinstance(p, b.IntParameter):
        lo = p.min_value if p.min_value is not None else 0
        hi = p.max_value if p.max_value is not None else None
        if hi is not None and lo > hi:
            lo = hi
        return lo
    if isinstance(p, b.FloatParameter):
        lo = p.min_value if p.min_value is not None else 0.0
        hi = p.max_value if p.max_value is not None else None
        if hi is not None and lo > hi:
            lo = hi
        return lo
    if isinstance(p, b.NoneParameter):
        return None
    if isinstance(p, b.LabelListParameter):
        return [label_sample(p.element)]
    if isinstance(p, b.LabelParameter):
        return label_sample(p)
    if isinstance(p, b.StringListParameter):
        if p.element.choices:
            return [min(p.element.choices)]
        return ["x"]
    if isinstance(p, b.ListOfParameter):
        if isinstance(p.element, (list, tuple)):
            # Tuple pattern: value is a list of (positional) rows
            return [[sample(e) for e in p.element]]
        return [sample(p.element)]
    if isinstance(p, b.ListParameter):
        return []
    if isinstance(p, b.DictParameter):
        return {k: sample(v) for k, v in p.attrs.items()}
    if isinstance(p, b.InstanceOfParameter):
        if isinstance(p.cls, str):
            return type(p.cls, (), {})()
        return instance_of(p.cls)
    if isinstance(p, b.SubclassOfParameter):
        if isinstance(p.cls, str):
            return type(p.cls, (), {})
        return p.cls
    if isinstance(p, b.REParameter):
        return "a+"
    return "x"


def minimal(p) -> Any:
    """Sample with only required no-default fields (dynamic defaults included)"""
    b = param_base(p)

    if isinstance(p, b.DictParameter):
        out = {}
        for k, v in p.attrs.items():
            if (
                v.required
                or has_dynamic_default(v)
                or (isinstance(v, b.DateTimeParameter) and v.default is not None)
            ):
                out[k] = minimal(v)
        return out
    if isinstance(p, b.DictListParameter):
        return [
            {
                k: minimal(v)
                for k, v in p.element.attrs.items()
                if v.required or (isinstance(v, b.DateTimeParameter) and v.default is not None)
            }
        ]
    if isinstance(p, b.ListOfParameter):
        if isinstance(p.element, (list, tuple)):
            return [[sample(e) for e in p.element]]
        return [sample(p.element)]
    if isinstance(p, b.StringListParameter):
        if p.element.choices:
            return [min(p.element.choices)]
        return ["x"]
    if isinstance(p, b.ORParameter):
        left, right = p.left, p.right
        return minimal(right) if isinstance(left, b.NoneParameter) else minimal(left)
    return sample(p)


def drop_required(p):
    """Return (data, key) - minimal data with one required field dropped, or None"""
    b = param_base(p)

    if isinstance(p, b.DictParameter):
        for k, v in p.attrs.items():
            if v.required and v.default is None:
                data = minimal(p)
                data.pop(k, None)
                return data
    if isinstance(p, b.DictListParameter):
        for k, v in p.element.attrs.items():
            if v.required and v.default is None:
                data = minimal(p)[0]
                data.pop(k, None)
                return [data]
    return None
