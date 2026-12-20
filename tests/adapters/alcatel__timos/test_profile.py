# ----------------------------------------------------------------------
# noc.adapters.alcatel__timos unittests
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
import pytest

# NOC modules
from noc.adapters.alcatel__timos.profile import AlcatelTIMOSProfile


class TestConvertInterfaceName:
    @pytest.mark.parametrize(
        ("value", "expected"),
        [
            ("0/1/1", "port0/1/1"),
        ],
    )
    def test_convert_interface_name(self, value: str, expected: str) -> None:
        assert AlcatelTIMOSProfile().convert_interface_name(value) == expected
