# ----------------------------------------------------------------------
# noc.adapters.ttronics__kub unittests
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
import pytest

# NOC modules
from noc.adapters.ttronics__kub.profile import TtronicsKUBProfile


class TestConvertInterfaceName:
    @pytest.mark.parametrize(
        ("value", "expected"),
        [
            ("1", "discrete input"),
            ("0/1", "voltage input 1"),
        ],
    )
    def test_convert_interface_name(self, value: str, expected: str) -> None:
        assert TtronicsKUBProfile().convert_interface_name(value) == expected
