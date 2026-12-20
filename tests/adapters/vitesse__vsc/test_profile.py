# ----------------------------------------------------------------------
# noc.adapters.vitesse__vsc unittests
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
import pytest

# NOC modules
from noc.adapters.vitesse__vsc.profile import VitesseVSCProfile


class TestConvertInterfaceName:
    @pytest.mark.parametrize(
        ("value", "expected"),
        [
            ("Gi 1/3", "GigabitEthernet 1/3"),
            ("2.5G 1/2", "2.5GigabitEthernet 1/2"),
            ("10G 1/1", "10GigabitEthernet 1/1"),
            ("VLAN 1", "VLAN1"),
        ],
    )
    def test_convert_interface_name(self, value: str, expected: str) -> None:
        assert VitesseVSCProfile().convert_interface_name(value) == expected
