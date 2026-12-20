# ----------------------------------------------------------------------
# noc.adapters.ire_polus__horizon unittests
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.adapters.ire_polus__horizon.profile import PolusParam


class TestPolusParamFromCode:
    def test_fan_sr_number(self) -> None:
        p = PolusParam.from_code("FAN1SrNumber", 0)
        assert (p.name, p.value, p.code, p.prefix, p.description) == (
            "FAN1SrNumber",
            0,
            "SrNumber",
            "FAN1",
            None,
        )

    def test_fan_state(self) -> None:
        p = PolusParam.from_code("FAN1State", 0)
        assert (p.name, p.value, p.code, p.prefix) == ("FAN1State", 0, "State", "FAN1")

    def test_no_prefix(self) -> None:
        p = PolusParam.from_code("DiskSpace", 0)
        assert (p.name, p.value, p.code, p.prefix) == ("DiskSpace", 0, "DiskSpace", None)

    def test_client_prefix(self) -> None:
        p = PolusParam.from_code("ClOutSetAtt", 0)
        assert (p.name, p.value, p.code, p.prefix) == ("ClOutSetAtt", 0, "SetAtt", "ClOut")

    def test_line_prefix(self) -> None:
        p = PolusParam.from_code("ptDirInCat", 0)
        assert (p.name, p.value, p.code, p.prefix) == ("ptDirInCat", 0, "Cat", "DirIn")

    def test_port_with_underscore(self) -> None:
        p = PolusParam.from_code("Cl_1_SetState", 0)
        assert (p.name, p.value, p.code, p.prefix) == (
            "Cl_1_SetState",
            0,
            "SetState",
            "Cl_1",
        )
        assert p.port == "Cl_1"

    def test_port_line(self) -> None:
        assert PolusParam.from_code("ptDirInCat", 0).port == "ptDirIn"

    def test_port_none(self) -> None:
        assert PolusParam.from_code("SetFactory", 0).port is None

    def test_channel_none(self) -> None:
        assert PolusParam.from_code("Cl_2_QSFP28_Lane_3_RxPwr", -2).channel is None

    def test_component_port(self) -> None:
        assert PolusParam.from_code("Cl_2_QSFP28_Lane_3_RxPwr", -2).component == "Cl_2"

    def test_value_none_string(self) -> None:
        p = PolusParam.from_code("FAN1State", "None")
        assert p.value is None
