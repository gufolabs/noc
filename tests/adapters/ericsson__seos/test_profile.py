# ----------------------------------------------------------------------
# noc.adapters.ericsson__seos unittests
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
import pytest

# NOC modules
from noc.adapters.ericsson__seos.profile import EricssonSEOSProfile


class TestConvertInterfaceName:
    @pytest.mark.parametrize(
        ("value", "expected"),
        [
            ("LAN    1/1/8", "1/1/8-LAN"),
            ("1/1/8-LAN", "1/1/8-LAN"),
        ],
    )
    def test_convert_interface_name(self, value: str, expected: str) -> None:
        assert EricssonSEOSProfile().convert_interface_name(value) == expected
