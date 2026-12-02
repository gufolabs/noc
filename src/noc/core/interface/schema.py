# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------
"""
Lowers typed ``returns`` contracts into the runtime Parameter tree used by
``clean_result`` / ``script_clean_result``.

Usage:

```python
class GetVersion(TypedDict, total=False):
    vendor: Required[str]
    image: NotRequired[str]

class IGetVersion(BaseInterface):
    returns = GetVersion
```

Supported constructs:

- primitives: str, int, float, bool, None
- list[T], list, dict[str, Any] / dict
- TypedDict (nested), Required / NotRequired
- Literal["a", "b"]  (choices)
- Enum class: str-Enum / IntEnum  (choices from member values)
- Union (X | Y)  (ORParameter)
- Annotated metadata: Convert(), defaults(), Ge(), Le(), Aliases(), Labels(),
  Re(), Regex(), Enum(), NoBin(), Strip(), VLANStack()
- NewType semantic types via the registry
  (MAC, IP, IPv4, IPv6, IPv4Prefix, IPv6Prefix, Prefix, RD, ASN, IfName,
  VLANID, VLANIDMap, OID, DateTime, Discriminator)
- bare class  -> InstanceOfParameter(cls)
- type[cls]   -> SubclassOfParameter(cls)
"""

# Python modules
import enum
from dataclasses import dataclass
from types import UnionType
from typing import (
    Annotated,
    Any,
    Literal,
    NotRequired,
    Required,
    Union,
    get_args,
    get_origin,
    get_type_hints,
    is_typeddict,
)

# NOC modules
from noc.core.adapters.types import (
    ASN,
    IP,
    MAC,
    OID,
    RD,
    VLANID,
    DateTime,
    Discriminator,
    IfName,
    IPv4,
    IPv4Prefix,
    IPv6,
    IPv6Prefix,
    Prefix,
    VLANIDMap,
)

from .parameter import (
    ASNParameter,
    BooleanParameter,
    DateTimeParameter,
    DictParameter,
    DiscriminatorParameter,
    FloatParameter,
    InstanceOfParameter,
    IntEnumParameter,
    InterfaceNameParameter,
    IntParameter,
    IPParameter,
    IPv4Parameter,
    IPv4PrefixParameter,
    IPv6Parameter,
    IPv6PrefixParameter,
    LabelListParameter,
    LabelParameter,
    ListOfParameter,
    ListParameter,
    MACAddressParameter,
    NoneParameter,
    OIDParameter,
    ORParameter,
    PrefixParameter,
    RDParameter,
    REParameter,
    REStringParameter,
    StringParameter,
    SubclassOfParameter,
    VLANIDMapParameter,
    VLANIDParameter,
    VLANStackParameter,
)
from .parameter import BaseParameter as Parameter

#
# Annotated metadata classes
#


@dataclass(frozen=True, slots=True)
class Convert:
    """Annotated metadata: wrap a single value into a list (ListOfParameter.convert)"""


@dataclass(frozen=True, slots=True)
class Ge:
    """Annotated metadata: minimum value (IntParameter/FloatParameter.min_value)"""

    value: int | float


@dataclass(frozen=True, slots=True)
class Le:
    """Annotated metadata: maximum value (IntParameter/FloatParameter.max_value)"""

    value: int | float


class Aliases:
    """Annotated metadata: value aliases (StringParameter.aliases)"""

    def __init__(self, **aliases: str) -> None:
        self.aliases = aliases


class Labels:
    """Annotated metadata: scoped labels (LabelParameter/LabelListParameter)"""

    def __init__(
        self,
        choices: set[str] | None = None,
        default_scope: str | None = None,
        scopes: list[str] | set[str] | None = None,
    ) -> None:
        self.choices = choices
        self.default_scope = default_scope
        self.scopes = set(scopes) if scopes else set()


class Re:
    """Annotated metadata: value must match the regular expression (REStringParameter)"""

    def __init__(self, rx: str) -> None:
        self.rx = rx


class Regex:
    """Annotated metadata: value must be a compilable regular expression (REParameter)"""


class Enum:
    """Annotated metadata: value is converted to the given IntEnum (IntEnumParameter)"""

    def __init__(self, enum: Any) -> None:
        self.enum = enum


class Instance:
    """Annotated metadata: value's class name must match (InstanceOfParameter)"""

    def __init__(self, cls: Any) -> None:
        self.cls = cls


class NoBin:
    """Annotated metadata: reject binary-form IP/MAC values (accept_bin=False)"""


class Strip:
    """Annotated metadata: strip surrounding whitespace (StringParameter.strip_value)"""


class VLANStack:
    """Annotated metadata: [VLANID, offset, ...] stack (VLANStackParameter)"""


def defaults(**kw: Any) -> dict[str, Any]:
    """
    Annotated metadata: default values for contract fields

    Applied to the fields of an Annotated TypedDict:

        GetVersion = Annotated[GetVersion, defaults(image="n/a")]
    """
    return {"__defaults__": kw}


# Semantic NewType -> Parameter class
_NEWTYPE_MAP: dict[Any, type[Parameter]] = {
    MAC: MACAddressParameter,
    IP: IPParameter,
    IPv4: IPv4Parameter,
    IPv6: IPv6Parameter,
    IPv4Prefix: IPv4PrefixParameter,
    IPv6Prefix: IPv6PrefixParameter,
    Prefix: PrefixParameter,
    RD: RDParameter,
    ASN: ASNParameter,
    IfName: InterfaceNameParameter,
    VLANID: VLANIDParameter,
    VLANIDMap: VLANIDMapParameter,
    OID: OIDParameter,
    DateTime: DateTimeParameter,
    Discriminator: DiscriminatorParameter,
}

# Builtin type -> Parameter class
_TYPE_MAP: dict[Any, type[Parameter]] = {
    str: StringParameter,
    int: IntParameter,
    bool: BooleanParameter,
    float: FloatParameter,
    type(None): NoneParameter,
}


def from_annotation(t: Any) -> Parameter:
    """
    Lower a typed interface contract into a runtime Parameter tree

    Args:
        t: Type object (TypedDict, Annotated, list[T], Union, NewType, builtin)

    Returns:
        BaseParameter tree with identical clean() semantics to the old DSL
    """
    meta: list[Any] = []
    origin = get_origin(t)
    if origin is Annotated:
        t, *meta = get_args(t)
        origin = get_origin(t)
    if origin in (Required, NotRequired):
        return from_annotation(get_args(t)[0])
    # Metadata that replaces the whole parameter
    for m in meta:
        if isinstance(m, Labels):
            if origin is list:
                return LabelListParameter(
                    choices=m.choices,
                    default_scope=m.default_scope,
                    allowed_scopes=m.scopes,
                )
            if t is str or origin is Literal:
                return LabelParameter(
                    choices=m.choices,
                    default_scope=m.default_scope,
                    allowed_scopes=m.scopes,
                )
        elif isinstance(m, Re) and t is str:
            return REStringParameter(regexp=m.rx)
        elif isinstance(m, Regex) and t is str:
            return REParameter()
        elif isinstance(m, VLANStack) and origin is list:
            return VLANStackParameter()
    if origin is Literal:
        args = get_args(t)
        if any(not isinstance(a, str) for a in args):
            msg = f"Non-string Literal choices are not supported: {t}"
            raise TypeError(msg)
        p = StringParameter(choices=set(args))
        return _apply_meta(p, meta)
    if origin in (Union, UnionType):
        union_parts = [from_annotation(a) for a in get_args(t)]
        result = union_parts[0]
        for part in union_parts[1:]:
            result = ORParameter(result, part)
        return result
    if origin is tuple:
        elems = tuple(from_annotation(a) for a in get_args(t))
        return ListOfParameter(element=list(elems))
    if origin is list:
        args = get_args(t)
        lp: Parameter = (
            ListOfParameter(element=from_annotation(args[0])) if args else ListParameter()
        )
        for m in meta:
            if isinstance(m, Convert):
                if isinstance(lp, ListOfParameter):
                    lp.convert = True
                else:
                    msg = "Convert metadata requires list[T], got bare list"
                    raise TypeError(msg)
            else:
                msg = f"Unsupported Annotated metadata for list: {m!r}"
                raise TypeError(msg)
        return lp
    if origin is dict:
        return DictParameter()
    if is_typeddict(t):
        d: dict[str, Any] = {}
        for m in meta:
            if isinstance(m, dict) and "__defaults__" in m:
                d = m["__defaults__"]
            else:
                msg = f"Unsupported Annotated metadata for TypedDict: {m!r}"
                raise TypeError(msg)
        attrs = {}
        for k, v in get_type_hints(t, include_extras=True).items():
            fp = from_annotation(v)
            fp.required = k in t.__required_keys__
            if k in d:
                fp.default = d[k]
            attrs[k] = fp
        return DictParameter(attrs=attrs)
    if t in _NEWTYPE_MAP:
        np = _NEWTYPE_MAP[t]()
        return _apply_meta(np, meta)
    if t in _TYPE_MAP:
        bp = _TYPE_MAP[t]()
        return _apply_meta(bp, meta)
    if isinstance(t, type) and issubclass(t, enum.Enum):
        ep: Parameter
        if issubclass(t, enum.IntEnum):
            ep = IntEnumParameter(enum=t)
        elif issubclass(t, str):
            # str-Enum: choices are the member values, values are stored as str
            ep = StringParameter(choices={m.value for m in t})
        else:
            msg = f"Only str-Enum and IntEnum contracts are supported: {t}"
            raise TypeError(msg)
        return _apply_meta(ep, meta)
    if origin is type:
        return SubclassOfParameter(get_args(t)[0])
    if isinstance(t, type) and t is not type:
        return InstanceOfParameter(t)
    msg = f"Unsupported interface contract type: {t!r}"
    raise TypeError(msg)


def _apply_meta(p: Parameter, meta: list[Any]) -> Parameter:
    for m in meta:
        if isinstance(m, (Ge, Le)) and isinstance(p, (IntParameter, FloatParameter)):
            if isinstance(m, Ge):
                p.min_value = m.value
            else:
                p.max_value = m.value
        elif isinstance(m, Aliases) and isinstance(p, StringParameter):
            p.aliases = m.aliases
        elif isinstance(m, Strip) and isinstance(p, StringParameter):
            p.strip_value = True
        elif isinstance(m, NoBin) and hasattr(p, "accept_bin"):
            p.accept_bin = False
        elif isinstance(m, Enum) and isinstance(p, IntParameter):
            return IntEnumParameter(enum=m.enum, required=p.required, default=p.default)
        elif isinstance(m, Instance):
            return InstanceOfParameter(m.cls, required=p.required, default=p.default)
        elif isinstance(m, dict) and "__defaults__" in m:
            dd = m["__defaults__"]
            assert len(dd) == 1, "per-field defaults metadata must have a single key"
            p.default = next(iter(dd.values()))
        else:
            msg = f"Unsupported Annotated metadata for {p.__class__.__name__}: {m!r}"
            raise TypeError(msg)
    return p
