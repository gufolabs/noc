# ----------------------------------------------------------------------
# Enum contract tests: StrEnum fields in typed interfaces
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

"""
Enum (StrEnum) contract tests.

Every enum field in a typed interface must work in both directions:

- an enum member in the payload is normalized to a plain ``str``
  (post-boundary data is canonical str, JSON/ClickHouse safe);
- a plain string is still accepted (back-compat with existing scripts).

Both directions must produce identical canonical data, and the
normalized value must be a real ``str``, not an enum member.

Also covered:

- enum fields keep their ``Aliases``/``defaults`` metadata;
- invalid values are rejected;
- input-side parameters built from enum choices (``clean``).
"""

# Python modules
import copy

# Third-party modules
import pytest

# NOC modules
from noc.sa.interfaces.igetbfdsessions import BfdClient, BfdState, IGetBFDSessions
from noc.sa.interfaces.igetbgppeer import BgpPeerType, IGetBGPPeer
from noc.sa.interfaces.igetcapabilities import Capability, IGetCapabilities
from noc.sa.interfaces.igetconfig import ConfigPolicy, IGetConfig
from noc.sa.interfaces.igetcpe import CpeState, CpeType, IGetCPE
from noc.sa.interfaces.igetmplsvpn import IGetMPLSVPN, VpnType
from noc.sa.interfaces.igetroutingtable import IGetRoutingTable, RouteProtocol
from noc.sa.interfaces.igetslaprobes import IGetSLAProbes, ProbeType

CASES = [
    pytest.param(
        {
            "iface": IGetSLAProbes,
            "members": [
                {
                    "group": "",
                    "name": "p1",
                    "status": True,
                    "type": ProbeType.DNS,
                    "target": "10.0.0.1",
                    "hw_timestamp": False,
                }
            ],
            "strings": [
                {
                    "group": "",
                    "name": "p1",
                    "status": True,
                    "type": "dns",
                    "target": "10.0.0.1",
                    "hw_timestamp": False,
                }
            ],
            "expected": [
                {
                    "group": "",
                    "name": "p1",
                    "status": True,
                    "type": "dns",
                    "target": "10.0.0.1",
                    "hw_timestamp": False,
                }
            ],
            "str_fields": [(0, "type")],
        },
        id="slaprobe-type",
    ),
    pytest.param(
        {
            "iface": IGetCPE,
            "members": [
                {
                    "id": "1",
                    "name": "c1",
                    "global_id": "00:11:22:33:44:55",
                    "status": CpeState.ACTIVE,
                    "type": CpeType.ONT,
                }
            ],
            "strings": [
                {
                    "id": "1",
                    "name": "c1",
                    "global_id": "00:11:22:33:44:55",
                    "status": "active",
                    "type": "ont",
                }
            ],
            "expected": [
                {
                    "id": "1",
                    "name": "c1",
                    "global_id": "00:11:22:33:44:55",
                    "status": "active",
                    "type": "ont",
                }
            ],
            "str_fields": [(0, "status"), (0, "type")],
        },
        id="cpe-status-type",
    ),
    pytest.param(
        {
            "iface": IGetRoutingTable,
            "members": [
                {
                    "forwarding_instance": "default",
                    "type": "VRF",
                    "prefixes": [
                        {
                            "prefix": "10.0.0.0/8",
                            "route": [
                                {
                                    "protocol": RouteProtocol.BGP,
                                    "selected": True,
                                }
                            ],
                        }
                    ],
                }
            ],
            "strings": [
                {
                    "forwarding_instance": "default",
                    "type": "VRF",
                    "prefixes": [
                        {
                            "prefix": "10.0.0.0/8",
                            "route": [
                                {
                                    "protocol": "BGP",
                                    "selected": True,
                                }
                            ],
                        }
                    ],
                }
            ],
            "expected": [
                {
                    "forwarding_instance": "default",
                    "type": "VRF",
                    "prefixes": [
                        {
                            "prefix": "10.0.0.0/8",
                            "route": [
                                {
                                    "protocol": "BGP",
                                    "selected": True,
                                    "metric": 1,
                                }
                            ],
                        }
                    ],
                }
            ],
            "str_fields": [(0, "prefixes", 0, "route", 0, "protocol")],
        },
        id="routingtable-protocol",
    ),
    pytest.param(
        {
            "iface": IGetBFDSessions,
            "members": [
                {
                    "remote_address": "10.0.0.2",
                    "local_interface": "Gi0/0/1",
                    "local_discriminator": 1,
                    "remote_discriminator": 2,
                    "state": BfdState.UP,
                    "clients": [BfdClient.BGP],
                    "tx_interval": 1000,
                    "multiplier": 3,
                    "detect_time": 3,
                }
            ],
            "strings": [
                {
                    "remote_address": "10.0.0.2",
                    "local_interface": "Gi0/0/1",
                    "local_discriminator": 1,
                    "remote_discriminator": 2,
                    "state": "UP",
                    "clients": ["BGP"],
                    "tx_interval": 1000,
                    "multiplier": 3,
                    "detect_time": 3,
                }
            ],
            "expected": [
                {
                    "remote_address": "10.0.0.2",
                    "local_interface": "Gi0/0/1",
                    "local_discriminator": 1,
                    "remote_discriminator": 2,
                    "state": "UP",
                    "clients": ["BGP"],
                    "tx_interval": 1000,
                    "multiplier": 3,
                    "detect_time": 3,
                }
            ],
            "str_fields": [(0, "state"), (0, "clients", 0)],
        },
        id="bfdsessions-state-clients",
    ),
]


# NOC modules
from noc.core.interface.parameter import InterfaceTypeError


def _get(container, path):
    for key in path:
        container = container[key]
    return container


@pytest.mark.parametrize("case", CASES)
def test_enum_result(case):
    """
    Enum member and plain string payloads must converge to the
    same canonical plain-str data
    """
    iface = case["iface"]
    from_members = iface().clean_result(copy.deepcopy(case["members"]))
    from_strings = iface().clean_result(case["strings"])
    assert from_members == case["expected"]
    assert from_strings == case["expected"]
    # Canonical data holds plain str, not enum members
    for path in case["str_fields"]:
        assert type(_get(from_members, path)) is str, path


def test_enum_result_default_injection():
    """
    Enum fields keep their defaults metadata
    """
    # CPE status: Required field with a default
    cpe = IGetCPE().clean_result(
        [{"id": "1", "name": "c1", "global_id": "00:11:22:33:44:55", "type": "ont"}]
    )
    assert cpe[0]["status"] == "active"
    assert type(cpe[0]["status"]) is str
    # BGP peer type: old-DSL default
    peers = IGetBGPPeer().clean_result(
        [{"peers": [{"local_as": 65000, "remote_address": "10.0.0.1", "disabled": False}]}]
    )
    assert peers[0]["peers"][0]["type"] == "internal"
    # ... and an enum member normalizes to plain str
    peers2 = IGetBGPPeer().clean_result(
        [
            {
                "peers": [
                    {
                        "type": BgpPeerType.EXTERNAL,
                        "local_as": 65000,
                        "remote_address": "10.0.0.1",
                        "disabled": False,
                    }
                ]
            }
        ]
    )
    assert peers2[0]["peers"][0]["type"] == "external"
    assert type(peers2[0]["peers"][0]["type"]) is str


def test_enum_result_alias():
    """
    Aliases metadata still applies over an enum field
    """
    vpn = IGetMPLSVPN().clean_result(
        [{"type": "ip", "status": True, "name": "x", "interfaces": ["Gi0/0/1"]}]
    )
    assert vpn[0]["type"] == "table"
    assert type(vpn[0]["type"]) is str
    # And an enum member passes through
    vpn2 = IGetMPLSVPN().clean_result(
        [
            {
                "type": VpnType.VRF,
                "status": True,
                "name": "x",
                "interfaces": ["Gi0/0/1"],
            }
        ]
    )
    assert vpn2[0]["type"] == "vrf"


def test_enum_result_invalid_rejected():
    """
    Values outside the enum choices are rejected
    """
    base = {
        "group": "",
        "name": "p1",
        "status": True,
        "target": "10.0.0.1",
        "hw_timestamp": False,
    }
    for bad in ("dzn", 42, None):
        with pytest.raises(InterfaceTypeError):
            IGetSLAProbes().clean_result([{**base, "type": bad}])


def test_enum_input_capability():
    """
    Input parameters built from enum choices accept both forms
    """
    out = IGetCapabilities().clean(only=[Capability.BGP, Capability.LLDP])
    assert out["only"] == ["bgp", "lldp"]
    out = IGetCapabilities().clean(only=["bgp", "lldp"])
    assert out["only"] == ["bgp", "lldp"]


def test_enum_input_config_policy():
    """
    Old-DSL input parameter built from an enum
    """
    assert IGetConfig().clean(policy=ConfigPolicy.STARTUP)["policy"] == "s"
    assert IGetConfig().clean(policy="r")["policy"] == "r"
    with pytest.raises(InterfaceTypeError):
        IGetConfig().clean(policy="x")


def test_plain_enum_rejected():
    """
    Non-str IntEnum/Enum contracts are rejected at import time
    """
    # Python modules
    import enum as enum_mod

    # NOC modules
    from noc.core.interface.schema import from_annotation

    class Color(enum_mod.Enum):
        RED = 1

    with pytest.raises(TypeError):
        from_annotation(Color)
