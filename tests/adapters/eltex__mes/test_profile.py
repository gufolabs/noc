# ----------------------------------------------------------------------
# noc.adapters.eltex__mes unittests
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
import pytest

# NOC modules
from noc.adapters.eltex__mes.profile import EltexMESProfile


class TestConvertInterfaceName:
    @pytest.mark.parametrize(
        ("value", "expected"),
        [
            ("gi1/0/1", "Gi 1/0/1"),
            ("gi1/0/1?", "Gi 1/0/1"),
            ("vlan 10", "Vl 10"),
        ],
    )
    def test_convert_interface_name(self, value: str, expected: str) -> None:
        assert EltexMESProfile().convert_interface_name(value) == expected
