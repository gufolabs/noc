# ----------------------------------------------------------------------
# noc.adapters.dlink__dxs_industrial_cli unittests
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
import pytest

# NOC modules
from noc.adapters.dlink__dxs_industrial_cli.profile import DLinkDxSIndustrialCLIProfile


class TestConvertInterfaceName:
    @pytest.mark.parametrize(
        ("value", "expected"),
        [
            ("eth1/0/1", "Eth1/0/1"),
            ("1/1", "Eth1/0/1"),
            ("port-channel 1", "Port-channel1"),
            ("mgmt_ipif 0", "mgmt_ipif0"),
        ],
    )
    def test_convert_interface_name(self, value: str, expected: str) -> None:
        assert DLinkDxSIndustrialCLIProfile().convert_interface_name(value) == expected
