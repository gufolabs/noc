# ----------------------------------------------------------------------
# noc.adapters.hp__officeconnect unittests
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
import pytest

# NOC modules
from noc.adapters.hp__officeconnect.profile import HPOfficeConnectProfile


class TestConvertInterfaceName:
    @pytest.mark.parametrize(
        ("value", "expected"),
        [
            ("TRK 1", "trk 1"),
            ("1 Gigabit - Level", "1"),
            ("CPU Interface", "cpu"),
        ],
    )
    def test_convert_interface_name(self, value: str, expected: str) -> None:
        assert HPOfficeConnectProfile().convert_interface_name(value) == expected
