# ----------------------------------------------------------------------
# noc.adapters.qtech__qsw2800 unittests
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
import pytest

# NOC modules
from noc.adapters.qtech__qsw2800.profile import QtechQSW2800Profile


class TestConvertInterfaceName:
    @pytest.mark.parametrize(
        ("value", "expected"),
        [
            ("Ethernet1/1", "Ethernet1/1"),
            ("Eth5/0/19", "Ethernet5/0/19"),
            ("1", "Ethernet1/1"),
        ],
    )
    def test_convert_interface_name(self, value: str, expected: str) -> None:
        assert QtechQSW2800Profile().convert_interface_name(value) == expected
