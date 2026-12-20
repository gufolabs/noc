# ---------------------------------------------------------------------
# Vendor: Qtech
# OS:     BFC_PBIC_S
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------


# Python module
# Python modules
import re

# NOC modules
# NOC module
from noc.core.profile.base import BaseProfile
from noc.core.snmp.get import parse_get_response_strict
from noc.core.validators import is_int


class QtechBFCPBICSProfile(BaseProfile):
    name = "Qtech.BFC_PBIC_S"
    # to one SNMP GET request
    snmp_metrics_get_chunk = 1
    # Timeout for snmp GET request
    snmp_metrics_get_timeout = 5

    snmp_response_parser = parse_get_response_strict

    rx_sensor_name = re.compile(r"^\d+$")
    rx_discrete_name = re.compile(r"^\d+/\d+$")

    SENSOR_NAME = {
        0: "discrete input",
        1: "load",
        2: "pulse",
        3: "vibration/shock",
        4: "resistance",
        9: "battery",
        10: "ups",
        21: "temperature",
    }

    def convert_interface_name(self, s):
        """
        Examples:
            QtechBFCPBICSProfile().convert_interface_name("1") -> 'load'
            QtechBFCPBICSProfile().convert_interface_name("0/1") -> 'discrete input 1'
        """
        match = self.rx_discrete_name.findall(s)
        if match:
            return f"{self.SENSOR_NAME.get(int(s.split('/')[0]))} {s.split('/')[1]}"
        if is_int(s):
            return self.SENSOR_NAME.get(int(s))
        return s
