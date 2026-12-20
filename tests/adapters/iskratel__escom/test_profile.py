# ----------------------------------------------------------------------
# noc.adapters.iskratel__escom unittests
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
import pytest

# NOC modules
from noc.adapters.iskratel__escom.profile import IskratelESCOMProfile


class TestConvertInterfaceName:
    @pytest.mark.parametrize(
        ("value", "expected"),
        [
            ("gi1/0/1", "Gi 1/0/1"),
            ("gi1/0/1?", "Gi 1/0/1"),
            ("p1", "Port-aggregator 1"),
        ],
    )
    def test_convert_interface_name(self, value: str, expected: str) -> None:
        assert IskratelESCOMProfile().convert_interface_name(value) == expected
