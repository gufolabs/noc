# ----------------------------------------------------------------------
# noc.adapters.qtech__bfc_pbic_s unittests
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
import pytest

# NOC modules
from noc.adapters.qtech__bfc_pbic_s.profile import QtechBFCPBICSProfile


class TestConvertInterfaceName:
    @pytest.mark.parametrize(
        ("value", "expected"),
        [
            ("1", "load"),
            ("0/1", "discrete input 1"),
        ],
    )
    def test_convert_interface_name(self, value: str, expected: str) -> None:
        assert QtechBFCPBICSProfile().convert_interface_name(value) == expected
