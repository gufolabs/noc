# ----------------------------------------------------------------------
# noc.adapters.tplink__t2600g unittests
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
import pytest

# NOC modules
from noc.adapters.tplink__t2600g.profile import TPLinkT2600GProfile


class TestConvertInterfaceName:
    @pytest.mark.parametrize(
        ("value", "expected"),
        [
            ("gigabitEthernet 1/0/24 : copper", "Gi1/0/24"),
            ("24", "Gi1/0/24"),
            ("ten-gigabitEthernet 1/0/25", "Te1/0/25"),
        ],
    )
    def test_convert_interface_name(self, value: str, expected: str) -> None:
        assert TPLinkT2600GProfile().convert_interface_name(value) == expected
