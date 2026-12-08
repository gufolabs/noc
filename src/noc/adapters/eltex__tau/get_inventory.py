# ---------------------------------------------------------------------
# Eltex.TAU.get_inventory
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.adapters.generic__host.get_inventory import Script as GetInventoryScript


class Script(GetInventoryScript):
    name = "Eltex.TAU.get_inventory"

    def get_chassis_sensors(self):
        return [
            {
                "name": "fxsMonitoringFanState",
                "status": True,
                "description": "Fan State",
                "measurement": "StatusEnum",
                "snmp_oid": "1.3.6.1.4.1.35265.1.9.10.9.0",
            },
            {
                "name": "fxsMonitoringFan1Rotate",
                "status": True,
                "description": "Fan1 Rotate (true/false)",
                "measurement": "StatusEnum",
                "snmp_oid": "1.3.6.1.4.1.35265.1.9.10.10.0",
            },
            {
                "name": "fxsMonitoringFan2Rotate",
                "status": True,
                "description": "Fan2 Rotate (true/false)",
                "measurement": "StatusEnum",
                "snmp_oid": "1.3.6.1.4.1.35265.1.9.10.11.0",
            },
            {
                "name": "fxsMonitoringPowerStatus",
                "status": True,
                "description": "Device Power (ac/dc)",
                "measurement": "StatusEnum",
                "snmp_oid": "1.3.6.1.4.1.35265.1.9.10.14.0",
            },
        ]
