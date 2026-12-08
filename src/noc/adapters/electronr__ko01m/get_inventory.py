# ---------------------------------------------------------------------
# ElectronR.KO01M.get_inventory
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules

# NOC modules
from noc.core.adapters.get_inventory import BaseGetInventory

from .profile import ElectronRKO01MProfile


class Script(BaseGetInventory[ElectronRKO01MProfile]):
    name = "ElectronR.KO01M.get_inventory"

    def get_chassis_sensors(self):
        r = [
            # tempIN
            {
                "name": "temp",
                "status": True,
                "description": "Значение температуры с внутреннего датчика",
                "measurement": "Celsius",
                "labels": ["noc::sensor::placement::internal", "noc::sensor::mode::temperature"],
                "snmp_oid": "1.3.6.1.4.1.35419.20.1.140.0",
            },
            {
                "name": "pulse",
                "status": True,
                "description": "Датчик числа импульсов",
                "measurement": "Scalar",
                "labels": ["noc::sensor::placement::external", "noc::sensor::mode::counter"],
                "snmp_oid": "1.3.6.1.4.1.35419.20.1.160.0",
            },
        ]
        # Optron input for 1 to 6
        r.extend(
            {
                "name": f"in{i}",
                "status": True,
                "description": f"Цифровой вход номер {i}",
                "measurement": "Scalar",
                "labels": ["noc::sensor::placement::external"],
                "snmp_oid": f"1.3.6.1.4.1.35419.20.1.{100 + i}.0",
            }
            for i in range(1, 6)
        )
        return r
