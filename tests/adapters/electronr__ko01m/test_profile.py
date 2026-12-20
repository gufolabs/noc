# ----------------------------------------------------------------------
# noc.adapters.electronr__ko01m unittests
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
import pytest

# NOC modules
from noc.adapters.electronr__ko01m.profile import ElectronRKO01MProfile


class TestConvertInterfaceName:
    @pytest.mark.parametrize(
        ("value", "expected"),
        [
            ("1", "DryContact 1"),
        ],
    )
    def test_convert_interface_name(self, value: str, expected: str) -> None:
        assert ElectronRKO01MProfile().convert_interface_name(value) == expected
