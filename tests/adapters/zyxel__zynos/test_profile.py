# ----------------------------------------------------------------------
# noc.adapters.zyxel__zynos unittests
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
import pytest

# NOC modules
from noc.adapters.zyxel__zynos.profile import ZyxelZyNOSProfile


class TestConvertInterfaceName:
    @pytest.mark.parametrize(
        ("value", "expected"),
        [
            ("1", "1"),
            ("swp00", "1"),
        ],
    )
    def test_convert_interface_name(self, value: str, expected: str) -> None:
        assert ZyxelZyNOSProfile().convert_interface_name(value) == expected
