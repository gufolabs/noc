# ----------------------------------------------------------------------
# noc.adapters.qtech__qos unittests
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
import pytest

# NOC modules
from noc.adapters.qtech__qos.profile import QtechQOSProfile


class TestConvertInterfaceName:
    @pytest.mark.parametrize(
        ("value", "expected"),
        [
            ("P1", "port1"),
        ],
    )
    def test_convert_interface_name(self, value: str, expected: str) -> None:
        assert QtechQOSProfile().convert_interface_name(value) == expected
