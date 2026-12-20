# ----------------------------------------------------------------------
# Typed interface returns - identity tests
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------
#
# Identity tests for the typed `returns` migration: the old DSL form
# (kept inline below) and the new typed form must produce identical
# clean_result / script_clean_result behavior.

# Python modules
from typing import Annotated, Any, Literal, NotRequired, Required, TypedDict

# Third-party modules
import pytest

# NOC modules
from noc.core.adapters.get_bgp_peer import IGetBGPPeer
from noc.core.adapters.get_chassis_id import IGetChassisID
from noc.core.adapters.get_config import IGetConfig
from noc.core.adapters.get_version import IGetVersion
from noc.core.interface.parameter import (
    ASNParameter,
    BooleanParameter,
    DictListParameter,
    DictParameter,
    InterfaceNameParameter,
    IPParameter,
    ListOfParameter,
    MACAddressParameter,
    RDParameter,
    StringParameter,
)
from noc.core.interface.parameter import BaseParameter as Parameter


class _OldIGetVersion:
    """Old DSL form of IGetVersion"""

    def __init__(self):
        # NOC modules
        from noc.core.interface.base import BaseInterface

        class _Old(BaseInterface):
            returns = DictParameter(
                attrs={
                    "vendor": StringParameter(),
                    "platform": StringParameter(),
                    "version": StringParameter(),
                    "image": StringParameter(required=False),
                    "attributes": DictParameter(required=False),
                }
            )

        self._i = _Old()

    def clean_result(self, data):
        return self._i.clean_result(data)


class _OldIGetConfig:
    def __init__(self):
        # NOC modules
        from noc.core.interface.base import BaseInterface

        class _Old(BaseInterface):
            returns = (
                ListOfParameter(
                    element=DictParameter(
                        attrs={"name": StringParameter(), "config": StringParameter()}
                    )
                )
                | StringParameter()
            )

        self._i = _Old()

    def clean_result(self, data):
        return self._i.clean_result(data)


class _OldIGetChassisID:
    def __init__(self):
        # NOC modules
        from noc.core.interface.base import BaseInterface

        class _Old(BaseInterface):
            returns = DictListParameter(
                attrs={
                    "first_chassis_mac": MACAddressParameter(required=False),
                    "last_chassis_mac": MACAddressParameter(required=False),
                },
                convert=True,
            )

        self._i = _Old()

    def clean_result(self, data):
        return self._i.clean_result(data)


class _OldIGetBGPPeer:
    def __init__(self):
        # NOC modules
        from noc.core.interface.base import BaseInterface

        class _Old(BaseInterface):
            returns = DictListParameter(
                attrs={
                    "virtual_router": StringParameter(required=False),
                    "router_id": RDParameter(required=False),
                    "peers": DictListParameter(
                        attrs={
                            "type": StringParameter(
                                choices=["internal", "external"], default="internal"
                            ),
                            "local_as": ASNParameter(),
                            "remote_address": IPParameter(),
                            "remote_as": ASNParameter(required=False),
                            "local_address": IPParameter(required=False),
                            "local_interface": InterfaceNameParameter(required=False),
                            "disabled": BooleanParameter(default=False),
                            "import_filter": StringParameter(required=False),
                            "export_filter": StringParameter(required=False),
                        }
                    ),
                }
            )

        self._i = _Old()

    def clean_result(self, data):
        return self._i.clean_result(data)

    def script_clean_result(self, profile, data):
        return self._i.script_clean_result(profile, data)


class _Profile:
    """Minimal fake profile for InterfaceNameParameter"""

    def convert_interface_name(self, name):
        return f"eth-{name}"


def _assert_identity(old, new, data, profile=None):
    if profile is None:
        assert old.clean_result(data) == new.clean_result(data)
    else:
        assert old.script_clean_result(profile, data) == new.script_clean_result(profile, data)


def _assert_both_fail(old, new, data):
    with pytest.raises(ValueError):
        old.clean_result(data)
    with pytest.raises(ValueError):
        new.clean_result(data)


def test_typed_returns_are_parameters() -> None:
    for cls in (IGetVersion, IGetConfig, IGetChassisID, IGetBGPPeer):
        assert isinstance(cls.returns, Parameter)


def test_class_level_defaults() -> None:
    # Class-level Annotated form (doc §3): GetVersion = Annotated[GetVersion, defaults(...)]
    # NOC modules
    from noc.core.interface.schema import defaults, from_annotation

    class Item(TypedDict, total=False):
        name: Required[str]
        kind: NotRequired[Literal["a", "b"]]

    ItemAnn = Annotated[Item, defaults(kind="a")]
    p = from_annotation(ItemAnn)
    assert isinstance(p, DictParameter)
    assert p.attrs["name"].required
    assert p.attrs["kind"].default == "a"
    assert p.attrs["kind"].choices == {"a", "b"}
    assert not p.attrs["kind"].required


VERSION_DATA: tuple[tuple[Any, bool], ...] = (
    (
        {"vendor": "Cisco", "platform": "IOS", "version": "15.9", "image": "x.bin"},
        False,
    ),
    ({"vendor": "Cisco", "platform": "IOS", "version": "15.9"}, False),  # optional image
    (
        {
            "vendor": "Cisco",
            "platform": "IOS",
            "version": "15.9",
            "attributes": {"a": 1},
            "extra_key": "pass through",
        },
        False,
    ),
    ({"platform": "IOS", "version": "15.9"}, True),  # required vendor missed
    ("not a dict", True),
)


@pytest.mark.parametrize(("data", "should_fail"), VERSION_DATA)
def test_get_version_identity(data, should_fail) -> None:
    old, new = _OldIGetVersion(), IGetVersion()
    if should_fail:
        _assert_both_fail(old, new, data)
    else:
        _assert_identity(old, new, data)


CONFIG_DATA: tuple[Any, ...] = (
    [{"name": "running", "config": "line1"}],
    "plain text config",
    [{"name": 1, "config": 2}],  # ints converted to str
)


@pytest.mark.parametrize("data", CONFIG_DATA)
def test_get_config_identity(data) -> None:
    old, new = _OldIGetConfig(), IGetConfig()
    _assert_identity(old, new, data)


def test_get_config_optional_keys() -> None:
    # Intentional divergence: GetConfigItem keys are optional.
    # The old DSL failed on a missing key and the union fallback
    # stringified the whole list; the new contract passes the
    # block through untouched.
    new = IGetConfig()
    assert new.clean_result([{"config": "no name"}]) == [{"config": "no name"}]
    assert new.clean_result([{"name": "no config"}]) == [{"name": "no config"}]


CHASSIS_DATA: tuple[tuple[Any, bool], ...] = (
    (
        [
            {
                "first_chassis_mac": "00:11:22:33:44:55",
                "last_chassis_mac": "00:11:22:33:44:56",
            }
        ],
        False,
    ),
    (
        {"first_chassis_mac": b"\x00\x11\x22\x33\x44\x55"},
        False,  # convert=True wraps single dict, bytes MAC normalized
    ),
    ([{"unknown_field": "pass through"}], False),
    (b"\x00\x11\x22\x33\x44\x55", True),  # bytes is not a dict
)


@pytest.mark.parametrize(("data", "should_fail"), CHASSIS_DATA)
def test_get_chassis_id_identity(data, should_fail) -> None:
    old, new = _OldIGetChassisID(), IGetChassisID()
    if should_fail:
        _assert_both_fail(old, new, data)
    else:
        _assert_identity(old, new, data)


BGP_DATA: tuple[tuple[Any, bool], ...] = (
    (
        [
            {
                "virtual_router": "vr1",
                "router_id": "100000L:100",
                "peers": [
                    {
                        "local_as": 65001,
                        "remote_address": "192.168.1.1",
                        "remote_as": 65002,
                        "local_interface": "Gi 1/0/1",
                    }
                ],
            }
        ],
        False,
    ),
    (
        [{"peers": [{"local_as": 1, "remote_address": "10.0.0.1"}]}],
        False,  # defaults: type=internal, disabled=False
    ),
    ([{"peers": [{"local_as": 1, "remote_address": "10.0.0.1", "type": "wrong"}]}], True),
    ([{"peers": [{"remote_address": "10.0.0.1"}]}], True),  # required local_as
)


@pytest.mark.parametrize(("data", "should_fail"), BGP_DATA)
def test_get_bgp_peer_identity(data, should_fail) -> None:
    old, new = _OldIGetBGPPeer(), IGetBGPPeer()
    profile = _Profile()
    if should_fail:
        _assert_both_fail(old, new, data)
    else:
        _assert_identity(old, new, data, profile=profile)
