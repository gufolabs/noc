# ----------------------------------------------------------------------
# noc.adapters.huawei__vrp.profile unittests
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
import pytest

# NOC modules
from noc.adapters.huawei__vrp.profile import HuaweiVRPProfile


class TestConvertInterfaceName:
    @pytest.mark.parametrize(
        ("value", "expected"),
        [
            ("XGE2/0/0", "XGigabitEthernet2/0/0"),
            ("Ten-GigabitEthernet2/0/0", "XGigabitEthernet2/0/0"),
            ("GE2/0/0", "GigabitEthernet2/0/0"),
            ("G2/0/0", "GigabitEthernet2/0/0"),
            ("Eth2/0/0", "Ethernet2/0/0"),
            ("MEth2/0/0", "M-Ethernet2/0/0"),
        ],
    )
    def test_convert_interface_name(self, value: str, expected: str) -> None:
        assert HuaweiVRPProfile().convert_interface_name(value) == expected


class TestCmpVersion:
    @pytest.mark.parametrize(
        ("version", "other_version", "expected"),
        [
            ("5.30 (V100R005C02B236)", "5.30", 0),
            ("5.30 (V100R005C02B236)", "5.40", -1),
            ("R006C02", "5.30 (V100R005C02B236)", 1),
            ("5.30 (V100R003C00SPC100)", "5.30 (V100R005C02B236)", -1),
            ("5.80 (V100R005C02SPC100)", "5.80 (V100R005C02B236)", 0),
            ("5.00 (V100R005C02SPC100)", "3.80 (V100R005C02B236)", 1),
            ("3.10 (V100R005C02SPC100)", "3.80 (V100R005C02B236)", -1),
        ],
    )
    def test_cmp_version(self, version: str, other_version: str, expected: int) -> None:
        assert HuaweiVRPProfile().cmp_version(version, other_version) == expected

    def test_cmp_version_invalid(self) -> None:
        assert HuaweiVRPProfile().cmp_version("100", "5.30 (V100R005C02B236)") is None
