# ----------------------------------------------------------------------
# noc.adapters.mikrotik__routeros.profile unittests
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
import pytest

# NOC modules
from noc.adapters.mikrotik__routeros.profile import MikroTikRouterOSProfile


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("sfp-sfpplus1,VLANS", "physical"),
        ("ether2,VLANS", "physical"),
        ("ether3", "physical"),
        ("vlan13", "SVI"),
    ],
)
def test_get_interface_type(value: str, expected: str) -> None:
    assert MikroTikRouterOSProfile().get_interface_type(value) == expected
