# ----------------------------------------------------------------------
# noc.adapters.h3c__vrp unittests
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
import pytest

# NOC modules
from noc.adapters.h3c__vrp.profile import H3CVRPProfile


class TestConvertInterfaceName:
    @pytest.mark.parametrize(
        ("value", "expected"),
        [
            ("GE2/0/0", "GigabitEthernet2/0/0"),
        ],
    )
    def test_convert_interface_name(self, value: str, expected: str) -> None:
        assert H3CVRPProfile().convert_interface_name(value) == expected
