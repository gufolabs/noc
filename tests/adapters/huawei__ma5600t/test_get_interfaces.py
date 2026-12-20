# ----------------------------------------------------------------------
# noc.adapters.huawei__ma5600t.get_interfaces unittests
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
import pytest

# NOC modules
from noc.adapters.huawei__ma5600t.get_interfaces import Script


@pytest.mark.parametrize(
    ("int_type", "shelf", "slot", "int_num", "expected"),
    [
        ("SHDSL", 0, 6, 10, 1476444800),
        ("Eth", 0, 7, 0, 234938368),
        ("ADSL", 0, 15, 46, 201452416),
        ("ADSL", 0, 0, 27, 201328320),
        ("VDSL", 0, 11, 46, 4160842624),
    ],
)
def test_snmp_index(int_type: str, shelf: int, slot: int, int_num: int, expected: int) -> None:
    assert Script.snmp_index(int_type, shelf, slot, int_num) == expected
