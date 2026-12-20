# ----------------------------------------------------------------------
# noc.adapters.edgecore__es unittests
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
import pytest

# NOC modules
from noc.adapters.edgecore__es.profile import EdgeCoreESProfile


class TestConvertInterfaceName:
    @pytest.mark.parametrize(
        ("value", "expected"),
        [
            ("Eth 1/ 1", "Eth 1/1"),
            ("Ethernet Port on unit 1, port 21", "Eth 1/21"),
            ("Port12", "Eth 1/12"),
            ("ethernet 1/1", "Eth 1/1"),
        ],
    )
    def test_convert_interface_name(self, value: str, expected: str) -> None:
        assert EdgeCoreESProfile().convert_interface_name(value) == expected
