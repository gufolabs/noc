# ----------------------------------------------------------------------
# noc.adapters.opticin__os unittests
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
import pytest

# NOC modules
from noc.adapters.opticin__os.profile import OpticinOSProfile


class TestConvertInterfaceName:
    @pytest.mark.parametrize(
        ("value", "expected"),
        [
            ("Port15", "Port 15"),
        ],
    )
    def test_convert_interface_name(self, value: str, expected: str) -> None:
        assert OpticinOSProfile().convert_interface_name(value) == expected
