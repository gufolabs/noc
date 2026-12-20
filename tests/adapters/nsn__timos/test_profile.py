# ----------------------------------------------------------------------
# noc.adapters.nsn__timos unittests
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
import pytest

# NOC modules
from noc.adapters.nsn__timos.profile import NSNTIMOSProfile


class TestConvertInterfaceName:
    @pytest.mark.parametrize(
        ("value", "expected"),
        [
            ("0/1/1", "0/1/1"),
            ('port3/1/9, 10-Gig Ethernet, "--Description To 0/20/1"', "3/1/9"),
            ("port0/1/1", "0/1/1"),
        ],
    )
    def test_convert_interface_name(self, value: str, expected: str) -> None:
        assert NSNTIMOSProfile().convert_interface_name(value) == expected
