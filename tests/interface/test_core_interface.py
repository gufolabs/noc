# ----------------------------------------------------------------------
# Core interface mechanisms — BaseParameter tree and BaseInterface
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------
"""
Contract tests for the mechanisms behind ``noc.core.interface``:

* parameter classes not covered by ``test_base.py``
  (OR, IntEnum, Discriminator, InterfaceName, Label, Model, Document,
  EmbeddedDocument);
* ``BaseInterface`` input pipeline: ``clean()`` / ``script_clean_input()``
  / ``script_clean_result()``, required-input enforcement, default
  injection, unknown-kwargs passthrough;
* ``get_form()`` / form field rendering;
* ``get_choices()`` — model-layer access to return-contract choices.
"""

# Python modules
from enum import IntEnum
from types import SimpleNamespace
from typing import Any

# Third-party modules
import pytest

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.interface.error import InterfaceTypeError
from noc.core.interface.parameter import (
    DiscriminatorParameter,
    DocumentParameter,
    EmbeddedDocumentParameter,
    IntEnumParameter,
    InterfaceNameParameter,
    IntParameter,
    LabelListParameter,
    LabelParameter,
    ModelParameter,
    ORParameter,
    StringParameter,
)
from noc.sa.interfaces.igetinterfaces import IGetInterfaces
from noc.sa.interfaces.igetslaprobes import IGetSLAProbes


def test_or_parameter() -> None:
    p = ORParameter(StringParameter(choices={"123"}), StringParameter(choices={"aaa"}))
    assert p.clean("123") == "123"  # left accepts
    assert p.clean("aaa") == "aaa"  # right accepts
    with pytest.raises(InterfaceTypeError):
        p.clean("b")  # both reject


def test_or_sugar() -> None:
    p = StringParameter(choices={"123"}) | StringParameter(choices={"aaa"})
    assert isinstance(p, ORParameter)
    assert p.clean("aaa") == "aaa"


def test_or_parameter_optional() -> None:
    p = ORParameter(StringParameter(required=False), StringParameter(required=False))
    assert p.clean(None) is None
    with pytest.raises(InterfaceTypeError):
        # both sides reject None
        ORParameter(IntParameter(required=False), IntParameter()).clean(None)


def test_int_enum_parameter() -> None:
    class Level(IntEnum):
        LOW = 0
        HIGH = 1

    p = IntEnumParameter(enum=Level)
    assert p.clean(1) is Level.HIGH
    assert p.clean(Level.LOW) is Level.LOW
    with pytest.raises(InterfaceTypeError):
        p.clean("abc")
    with pytest.raises(InterfaceTypeError):
        # out-of-range must be InterfaceTypeError, not raw ValueError
        p.clean(9)


def test_discriminator_parameter() -> None:
    p = DiscriminatorParameter()
    assert p.clean("lambda::1234") == "lambda::1234"
    assert p.clean("vlan::100") == "vlan::100"
    with pytest.raises(InterfaceTypeError):
        p.clean("bogus::1")


def test_interface_name_parameter() -> None:
    p = InterfaceNameParameter()
    profile = SimpleNamespace(convert_interface_name=lambda v: str(v.upper()))
    assert p.script_clean_input(profile, "Eth0") == "ETH0"
    assert p.script_clean_result(profile, "Eth0") == "ETH0"


def test_label_parameter() -> None:
    p = LabelParameter(default_scope="default")
    assert p.clean("x") == "default::x"
    assert p.clean("custom::x") == "custom::x"
    with pytest.raises(InterfaceTypeError):
        LabelParameter().clean("x")  # no scope, no default_scope


def test_label_parameter_scopes() -> None:
    p = LabelParameter(allowed_scopes={"default"})
    assert p.clean("default::x") == "default::x"
    with pytest.raises(InterfaceTypeError):
        p.clean("other::x")


def test_label_parameter_choices_aliases() -> None:
    p = LabelParameter(choices={"default::a"}, aliases={"alias": "default::a"})
    assert p.clean("default::a") == "default::a"
    assert p.clean("alias") == "default::a"
    with pytest.raises(InterfaceTypeError):
        p.clean("default::b")


def test_label_list_parameter() -> None:
    p = LabelListParameter(default_scope="default")
    assert p.clean(["a", "b::c"]) == ["default::a", "b::c"]


def test_model_parameter() -> None:
    class DoesNotExist(Exception):
        pass

    found = object()
    model = SimpleNamespace(
        DoesNotExist=DoesNotExist, objects=SimpleNamespace(get=lambda pk: found)
    )
    p = ModelParameter(model=model)
    assert p.clean(1) is found
    with pytest.raises(InterfaceTypeError):
        p.clean("abc")
    with pytest.raises(InterfaceTypeError):
        p.clean(None)

    model404 = SimpleNamespace(
        DoesNotExist=DoesNotExist,
        objects=SimpleNamespace(get=lambda pk: (_ for _ in ()).throw(DoesNotExist)),
    )
    with pytest.raises(InterfaceTypeError):
        ModelParameter(model=model404).clean(1)


def test_document_parameter() -> None:
    found = object()
    doc = SimpleNamespace(get_by_id=lambda v: found)
    p = DocumentParameter(document=doc)
    assert p.clean("1") is found
    with pytest.raises(InterfaceTypeError):
        DocumentParameter(document=SimpleNamespace(get_by_id=lambda v: None)).clean("1")
    with pytest.raises(InterfaceTypeError):
        DocumentParameter(document=SimpleNamespace(get_by_id=lambda v: None)).clean(None)


def test_embedded_document_parameter() -> None:
    class FloatField:
        pass

    class Doc:
        _fields: dict[str, Any] = {"f": FloatField()}

        def __init__(self, **kw: Any) -> None:
            self.__dict__.update(kw)

    p = EmbeddedDocumentParameter(document=Doc)
    assert p.clean({"f": 1.5}).f == 1.5
    with pytest.raises(InterfaceTypeError):
        p.clean("not-a-dict")


def test_base_parameter_optional_default() -> None:
    p = StringParameter(required=False, default="x")
    assert p.clean(None) == "x"
    assert p.clean(None) == "x"


def test_get_form() -> None:
    class IForm(BaseInterface):
        user = StringParameter()
        mode = StringParameter(required=False)
        returns = None

    form = IForm().get_form()
    assert [f["name"] for f in form] == ["user", "mode"]
    assert form[0]["allowBlank"] is False
    assert form[1]["allowBlank"] is True


def test_get_form_custom() -> None:
    class IForm2(BaseInterface):
        form = [{"xtype": "textfield", "name": "custom"}]

    assert IForm2().get_form() == [{"xtype": "textfield", "name": "custom"}]


def test_interface_clean_missing_required() -> None:
    class IReq(BaseInterface):
        user = StringParameter()

    with pytest.raises(InterfaceTypeError, match="required"):
        IReq().clean()
    assert IReq().clean(user="ok") == {"user": "ok"}


def test_interface_clean_default_injection() -> None:
    class IDefault(BaseInterface):
        mode = StringParameter(required=True, default="auto")

    assert IDefault().clean() == {"mode": "auto"}
    assert IDefault().clean(mode="manual") == {"mode": "manual"}


def test_interface_clean_unknown_kwargs() -> None:
    class IPass(BaseInterface):
        user = StringParameter()

    out = IPass().clean(user="a", extra="b")
    assert out["extra"] == "b"  # unknown names pass through


def test_interface_clean_none_skipped() -> None:
    class INone(BaseInterface):
        user = StringParameter(required=False)

    assert INone().clean(user=None) == {}


def test_interface_script_clean_result_with_profile() -> None:
    # NOC modules
    from noc.sa.interfaces.types import IfName

    class IIfName(BaseInterface):
        returns = IfName

    profile = SimpleNamespace(convert_interface_name=lambda v: str(v.upper()))
    assert IIfName().script_clean_result(profile, result="eth0") == "ETH0"


def test_interface_has_required_params() -> None:
    class IReq2(BaseInterface):
        user = StringParameter()
        opt = StringParameter(required=False)

    assert IReq2().has_required_params
    assert IReq2().requires_input()

    class IEmpty(BaseInterface):
        returns = None

    assert not IEmpty().has_required_params


def test_get_choices() -> None:
    assert IGetSLAProbes.get_choices("type") == {
        "icmp-echo",
        "path-jitter",
        "udp-jitter",
        "udp-echo",
        "tcp-connect",
        "http-get",
        "dns",
        "ftp",
        "dhcp",
        "owamp",
        "twamp",
    }
    # top-level field
    assert IGetInterfaces.get_choices("type") == {
        "table",
        "bridge",
        "vrf",
        "vll",
        "vpls",
        "evpn",
        "vxlan",
    }
    # nested: dot-separated path, list containers traversed automatically
    assert IGetInterfaces.get_choices("interfaces.type") == {
        "physical",
        "SVI",
        "aggregated",
        "loopback",
        "management",
        "null",
        "tunnel",
        "other",
        "template",
        "dry",
        "internal",
        "unknown",
        "virtual",
    }


def test_get_choices_errors() -> None:
    class IPlain(BaseInterface):
        returns = None

    class IWithout(BaseInterface):
        user = StringParameter()

    # no contract declared at all (annotation-only on the base class)
    with pytest.raises(ValueError, match="contract"):
        IWithout.get_choices("a")
    with pytest.raises(ValueError, match="contract"):
        IPlain.get_choices("a")
    with pytest.raises(ValueError, match="Cannot resolve"):
        IGetSLAProbes.get_choices("nope")
    with pytest.raises(ValueError, match="has no choices"):
        IGetSLAProbes.get_choices("vrf")
    with pytest.raises(TypeError):
        IGetSLAProbes.get_choices()  # no args
