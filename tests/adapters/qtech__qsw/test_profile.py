# ----------------------------------------------------------------------
# noc.adapters.qtech__qsw unittests
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
import pytest

# NOC modules
from noc.adapters.qtech__qsw.profile import QtechQSWProfile


class TestConvertInterfaceName:
    @pytest.mark.parametrize(
        ("value", "expected"),
        [
            ("Ethernet1/1", "Ethernet1/1"),
            ("1", "Ethernet1/1"),
        ],
    )
    def test_convert_interface_name(self, value: str, expected: str) -> None:
        assert QtechQSWProfile().convert_interface_name(value) == expected
