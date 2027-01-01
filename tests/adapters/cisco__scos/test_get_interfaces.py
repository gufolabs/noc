# ---------------------------------------------------------------------
# noc.adapters.cisco__scos.get_interfaces tests
# ---------------------------------------------------------------------
# Copyright (C) 2007-2027 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
import pytest

# NOC modules
from noc.adapters.cisco__scos.get_interfaces import Script

# Sample output of "show interface <name>" matching Script.rx_ip (anchored at start)
SHOW_INTERFACE_OUTPUT = "ip address: 192.0.2.10\nsubnet mask: 255.255.255.0\n"


@pytest.fixture
def script() -> Script:
    s = object.__new__(Script)
    s.cli = lambda cmd, **_: SHOW_INTERFACE_OUTPUT  # ty: ignore[invalid-assignment] -- mock
    return s


def test_get_ipaddr_returns_cidr_string(script: Script) -> None:
    r = script.get_ipaddr("GigabitEthernet0/1")
    assert r == ["192.0.2.10/24"]
    assert all(isinstance(x, str) for x in r)


def test_get_ipaddr_no_match() -> None:
    s = object.__new__(Script)
    s.cli = lambda cmd, **_: "no ip configured\n"  # ty: ignore[invalid-assignment] -- mock
    assert s.get_ipaddr("GigabitEthernet0/1") is None
