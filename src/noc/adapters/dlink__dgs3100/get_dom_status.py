# ---------------------------------------------------------------------
# DLink.DGS3100.get_interface_status
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_dom_status import BaseGetDOMStatus, GetDOMStatusItem

from .profile import DLinkDGS3100Profile


class Script(BaseGetDOMStatus[DLinkDGS3100Profile]):
    name = "DLink.DGS3100.get_dom_status"
    rx_line = re.compile(
        r"^\s+(?P<interface>\d+:\d+)\s+(?P<temp_c>\S+)\s+(?P<voltage_v>\S+)\s+(?P<current_ma>\S+)\s+(?P<optical_tx_dbm>\S+)\s+(?P<optical_rx_dbm>\S+)\s+\S+",
        re.IGNORECASE | re.MULTILINE,
    )

    def execute(self, interface=None, **kwargs: Any) -> list[GetDOMStatusItem]:
        if interface is None:
            interface = "9-24"
        try:
            s = self.cli(f"show optical-transceiver {interface}")
        except self.CLISyntaxError as e:
            raise self.NotSupportedError from e

        r = []
        for match in self.rx_line.finditer(s):
            temp_c = match.group("temp_c")
            if temp_c in ("N/A", "N/S"):
                temp_c = None
            voltage_v = match.group("voltage_v")
            if voltage_v in ("N/A", "N/S"):
                voltage_v = None
            current_ma = match.group("current_ma")
            if current_ma in ("N/A", "N/S"):
                current_ma = None
            optical_rx_dbm = match.group("optical_rx_dbm")
            if optical_rx_dbm in ("N/A", "N/S"):
                optical_rx_dbm = None
            optical_tx_dbm = match.group("optical_tx_dbm")
            if optical_tx_dbm in ("N/A", "N/S"):
                optical_tx_dbm = None
            r.append(
                {
                    "interface": match.group("interface"),
                    "temp_c": temp_c,
                    "voltage_v": voltage_v,
                    "current_ma": current_ma,
                    "optical_rx_dbm": optical_rx_dbm,
                    "optical_tx_dbm": optical_tx_dbm,
                }
            )
        return cast("list[GetDOMStatusItem]", r)
