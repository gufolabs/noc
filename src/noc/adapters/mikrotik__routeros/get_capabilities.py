# ---------------------------------------------------------------------
# MikroTik.RouterOS.get_capabilities_ex
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re

# NOC modules
from noc.adapters.generic__host.get_capabilities import false_on_cli_error
from noc.core.adapters.get_capabilities import BaseGetCapabilities

from .profile import MikroTikRouterOSProfile


class Script(BaseGetCapabilities[MikroTikRouterOSProfile]):
    name = "MikroTik.RouterOS.get_capabilities"
    cache = True

    rx_discover_interfaces = re.compile(
        r"discover-interface-list: (?P<list>\S+)\s*\n", re.MULTILINE
    )
    rx_lldp = re.compile(r"(?:lldp\s*\n|protocol: .*lldp)", re.MULTILINE)
    rx_cdp = re.compile(r"(?:cdp\s*\n|protocol: cdp)", re.MULTILINE)

    def execute_platform_cli(self, caps) -> None:
        c = self.scripts.get_license()
        caps["MikroTik | RouterOS | License | SoftwareID"] = c["software-id"]
        caps["MikroTik | RouterOS | License | Level"] = c["nlevel"]
        if c.get("upgradable-to"):
            caps["MikroTik | RouterOS | License | Upgradable To"] = c["upgradable-to"]

    def has_cdp_cli(self):
        """
        Check box has cdp enabled
        """
        c = self.cli("/ip neighbor discovery-settings print without-paging", cached=True)
        if self.ensure_search(self.rx_discover_interfaces, c)["list"] != "none":
            return self.rx_cdp.search(c) is not None
        return False

    def has_lldp_cli(self):
        """
        Check box has lldp enabled
        """
        c = self.cli("/ip neighbor discovery-settings print without-paging", cached=True)
        if self.ensure_search(self.rx_discover_interfaces, c)["list"] != "none":
            return self.rx_lldp.search(c) is not None
        return False

    @false_on_cli_error
    def has_ipv6_cli(self):
        """
        Check box has lldp enabled
        """
        return "disable-ipv6: no" in self.cli("/ipv6/settings/print without-paging")
