# ----------------------------------------------------------------------
# noc.adapters.hp__comware unittests
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
import pytest

# NOC modules
from noc.adapters.hp__comware.profile import HPComwareProfile


class TestConvertInterfaceName:
    @pytest.mark.parametrize(
        ("value", "expected"),
        [
            ("GE2/0/0", "GigabitEthernet2/0/0"),
            ("XGE2/0/0", "Ten-GigabitEthernet2/0/0"),
            ("BAGG2", "Bridge-Aggregation2"),
        ],
    )
    def test_convert_interface_name(self, value: str, expected: str) -> None:
        assert HPComwareProfile().convert_interface_name(value) == expected
