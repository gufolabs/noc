# ----------------------------------------------------------------------
# from_annotation() — annotation lowering factory
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------
"""
Direct contract tests for ``noc.core.interface.schema.from_annotation``:
each annotation form is lowered to the expected parameter class.
"""

# Python modules
from datetime import datetime
from enum import IntEnum, StrEnum
from typing import Annotated, Literal, NotRequired, Required, TypedDict

# Third-party modules
import pytest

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
from noc.core.interface.parameter import (
    ASNParameter,
    BaseParameter,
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
    ListOfParameter,
    MACAddressParameter,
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
from noc.core.interface.schema import (
    Aliases,
    Convert,
    Ge,
    Instance,
    Labels,
    Le,
    NoBin,
    Re,
    Regex,
    Strip,
    VLANStack,
    defaults,
    from_annotation,
)


def test_newtypes() -> None:
    checks: list[tuple[object, type[BaseParameter]]] = [
        (MAC, MACAddressParameter),
        (IP, IPParameter),
        (IPv4, IPv4Parameter),
        (IPv6, IPv6Parameter),
        (IPv4Prefix, IPv4PrefixParameter),
        (IPv6Prefix, IPv6PrefixParameter),
        (Prefix, PrefixParameter),
        (RD, RDParameter),
        (ASN, ASNParameter),
        (IfName, InterfaceNameParameter),
        (VLANID, VLANIDParameter),
        (VLANIDMap, VLANIDMapParameter),
        (OID, OIDParameter),
        (DateTime, DateTimeParameter),
        (Discriminator, DiscriminatorParameter),
    ]
    for t, expected in checks:
        p = from_annotation(t)
        assert isinstance(p, expected), f"{t} -> {type(p).__name__}"


def test_scalars() -> None:
    assert isinstance(from_annotation(str), StringParameter)
    assert isinstance(from_annotation(int), IntParameter)
    assert isinstance(from_annotation(float), FloatParameter)
    assert isinstance(from_annotation(bool), BooleanParameter)


def test_typeddict() -> None:
    class Ret(TypedDict, total=False):
        a: Required[str]
        b: NotRequired[int]

    p = from_annotation(Ret)
    assert isinstance(p, DictParameter)
    assert isinstance(p.attrs["a"], StringParameter)
    assert p.attrs["a"].required
    assert not p.attrs["b"].required


def test_typeddict_functional() -> None:
    p = from_annotation(TypedDict("Ret", {"a-b": str}))
    assert isinstance(p, DictParameter)
    assert "a-b" in p.attrs


def test_nested_typeddict_and_lists() -> None:
    class Item(TypedDict):
        n: str

    class Ret(TypedDict):
        items: list[Item]
        plain: list[str]
        mapping: dict[str, int]

    p = from_annotation(Ret)
    assert isinstance(p, DictParameter)
    assert isinstance(p.attrs["items"], ListOfParameter)
    assert isinstance(p.attrs["items"].element, DictParameter)
    assert isinstance(p.attrs["plain"], ListOfParameter)
    assert isinstance(p.attrs["plain"].element, StringParameter)
    assert isinstance(p.attrs["mapping"], DictParameter)


def test_union() -> None:
    p = from_annotation(int | str)
    assert isinstance(p, ORParameter)
    assert p.clean("x") == "x"
    assert p.clean(5) == 5


def test_tuple() -> None:
    p = from_annotation(tuple[str])
    assert isinstance(p, ListOfParameter)
    assert all(isinstance(e, StringParameter) for e in p.element)


def test_literal() -> None:
    p = from_annotation(Literal["a", "b"])
    assert isinstance(p, StringParameter)
    assert p.choices == {"a", "b"}
    with pytest.raises(TypeError):
        from_annotation(Literal[1, 2])


def test_str_enum() -> None:
    class Kind(StrEnum):
        A = "a"
        B = "b"

    p = from_annotation(Kind)
    assert isinstance(p, StringParameter)
    assert p.choices == {"a", "b"}


def test_int_enum() -> None:
    class Level(IntEnum):
        LOW = 0
        HIGH = 1

    p = from_annotation(Level)
    assert isinstance(p, IntEnumParameter)
    assert p.enum is Level


def test_defaults() -> None:
    p = from_annotation(Annotated[str, defaults(a="x")])
    assert p.default == "x"
    assert p.required


def test_aliases() -> None:
    p = from_annotation(Annotated[str, Aliases(**{"ip": "table"})])
    assert isinstance(p, StringParameter)
    assert p.aliases == {"ip": "table"}


def test_re_and_regex() -> None:
    # Re: value must match the given expression
    p = from_annotation(Annotated[str, Re("^[0-9]+$")])
    assert isinstance(p, REStringParameter)
    assert p.clean("123") == "123"
    with pytest.raises(ValueError):
        p.clean("abc")
    # Regex: value itself must be a compilable regular expression
    p = from_annotation(Annotated[str, Regex()])
    assert isinstance(p, REParameter)
    assert p.clean("^[0-9]+$") == "^[0-9]+$"
    with pytest.raises(ValueError):
        p.clean("(unclosed")


def test_ge_le() -> None:
    p = from_annotation(Annotated[int, Ge(1), Le(9)])
    assert isinstance(p, IntParameter)
    assert p.min_value == 1
    assert p.max_value == 9


def test_nobin() -> None:
    p = from_annotation(Annotated[MAC, NoBin()])
    assert isinstance(p, MACAddressParameter)
    assert not p.accept_bin


def test_strip() -> None:
    p = from_annotation(Annotated[str, Strip()])
    assert isinstance(p, StringParameter)
    assert p.strip_value
    assert p.clean(" x ") == "x"


def test_labels() -> None:
    p = from_annotation(Annotated[list[str], Labels(default_scope="s", scopes=["s", "t"])])
    assert isinstance(p, LabelListParameter)
    assert p.element.default_scope == "s"


def test_vlanstack() -> None:
    p = from_annotation(Annotated[list[int], VLANStack()])
    assert isinstance(p, VLANStackParameter)


def test_instance() -> None:
    p = from_annotation(Annotated[object, Instance("User")])
    assert isinstance(p, InstanceOfParameter)


def test_subclassof() -> None:
    p = from_annotation(type[str])
    assert isinstance(p, SubclassOfParameter)


def test_convert_list() -> None:
    class Item(TypedDict):
        n: str

    p = from_annotation(Annotated[list[Item], Convert()])
    assert isinstance(p, ListOfParameter)
    assert p.convert


def test_bare_list_and_dict() -> None:
    # bare container classes: instance-of contract
    assert isinstance(from_annotation(list), InstanceOfParameter)
    assert isinstance(from_annotation(dict), InstanceOfParameter)


def test_datetime_newtype_clean() -> None:
    p = from_annotation(DateTime)
    d = datetime(2026, 1, 1, 12, 0, 0)
    assert p.clean(d) == "2026-01-01T12:00:00"
