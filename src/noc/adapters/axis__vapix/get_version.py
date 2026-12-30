# ---------------------------------------------------------------------
# Axis.VAPIX.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import AxisVAPIXProfile


class Script(BaseGetVersion[AxisVAPIXProfile]):
    name = "Axis.VAPIX.get_version"
    cache = True

    def execute(self, **kwargs: Any) -> GetVersion:
        c = self.profile.get_dict(self)
        """
        root.Brand.Brand=AXIS
        root.Brand.ProdFullName=AXIS 211 Network Camera
        root.Brand.ProdShortName=AXIS 211
        root.Brand.ProdNbr=211
        root.Brand.ProdType=Network Camera
        root.Brand.WebURL=http://www.axis.com/
        """
        platform = c.get("root.Brand.ProdNbr")  # I don't sure
        version = c.get("root.Properties.Firmware.Version")

        r = {"vendor": "Axis", "platform": platform, "version": version, "attributes": {}}
        if "root.Properties.System.SerialNumber" in c:
            r["attributes"]["Serial Number"] = c["root.Properties.System.SerialNumber"]
        if "root.Properties.Firmware.BuildDate" in c:
            r["attributes"]["Build Date"] = c["root.Properties.Firmware.BuildDate"]
        return cast("GetVersion", r)
