# ---------------------------------------------------------------------
# Eltex.MA4000.get_dom_status
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_dom_status import BaseGetDOMStatus, GetDOMStatusItem
from noc.core.text import parse_table

from .profile import EltexMA4000Profile


class Script(BaseGetDOMStatus[EltexMA4000Profile]):
    name = "Eltex.MA4000.get_dom_status"

    def execute(self, interface=None, **kwargs: Any) -> list[GetDOMStatusItem]:
        r = []
        if interface is None:
            interface = "all"
        c = self.cli(f"show sfp front-port {interface}")
        t = parse_table(c, allow_wrap=True)
        for i in t:
            port = " ".join(i[0].split())
            if not port.startswith("front-port"):
                continue
            temp_c = i[1]
            if temp_c in ["N/A", "N/S"]:
                temp_c = None
            voltage_v = i[2]
            if voltage_v in ["N/A", "N/S"]:
                voltage_v = None
            current_ma = i[3]
            if current_ma in ["N/A", "N/S"]:
                current_ma = None
            optical_rx_dbm = i[4]
            if optical_rx_dbm in ["N/A", "N/S"]:
                optical_rx_dbm = None
            optical_tx_dbm = i[5]
            if optical_tx_dbm in ["N/A", "N/S"]:
                optical_tx_dbm = None
            r.append(
                {
                    "interface": port,
                    "temp_c": temp_c,
                    "voltage_v": voltage_v,
                    "current_ma": current_ma,
                    "optical_rx_dbm": optical_rx_dbm,
                    "optical_tx_dbm": optical_tx_dbm,
                }
            )
        return cast("list[GetDOMStatusItem]", r)
