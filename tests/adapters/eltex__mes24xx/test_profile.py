# ----------------------------------------------------------------------
# noc.adapters.eltex__mes24xx unittests
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
import pytest

# NOC modules
from noc.adapters.eltex__mes24xx.profile import EltexMES24xxProfile


class TestConvertInterfaceNameCisco:
    @pytest.mark.parametrize(
        ("value", "expected"),
        [
            ("gi1/0/1", "Gi 1/0/1"),
        ],
    )
    def test_convert_interface_name_cisco(self, value: str, expected: str) -> None:
        assert EltexMES24xxProfile().convert_interface_name_cisco(value) == expected
