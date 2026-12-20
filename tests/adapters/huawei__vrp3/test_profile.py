# ----------------------------------------------------------------------
# noc.adapters.huawei__vrp3 unittests
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
import pytest

# NOC modules
from noc.adapters.huawei__vrp3.profile import HuaweiVRP3Profile


class TestConvertInterfaceName:
    @pytest.mark.parametrize(
        ("value", "expected"),
        [
            ("ADL 0/1/1", "ADSL:0/1/1"),
            ("ADL   0   1   1", "ADSL:0/1/1"),
        ],
    )
    def test_convert_interface_name(self, value: str, expected: str) -> None:
        assert HuaweiVRP3Profile().convert_interface_name(value) == expected
