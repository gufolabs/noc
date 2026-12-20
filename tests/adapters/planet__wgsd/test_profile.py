# ----------------------------------------------------------------------
# noc.adapters.planet__wgsd unittests
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
import pytest

# NOC modules
from noc.adapters.planet__wgsd.profile import PlanetWGSDProfile


class TestConvertInterfaceName:
    @pytest.mark.parametrize(
        ("value", "expected"),
        [
            ("19", "vlan 19"),
        ],
    )
    def test_convert_interface_name(self, value: str, expected: str) -> None:
        assert PlanetWGSDProfile().convert_interface_name(value) == expected
