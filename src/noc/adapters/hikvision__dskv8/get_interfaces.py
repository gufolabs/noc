# ---------------------------------------------------------------------
# Hikvision.DSKV8.get_interfaces
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, cast
from xml.etree import ElementTree as ET

# NOC modules
from noc.core.adapters.get_interfaces import BaseGetInterfaces, GetInterfaces
from noc.core.ip import IPv4, IPv6
from noc.core.script.http.base import HTTPError

from .profile import HikvisionDSKV8Profile


class Script(BaseGetInterfaces[HikvisionDSKV8Profile]):
    name = "Hikvision.DSKV8.get_interfaces"

    def execute(self, **kwargs: Any) -> list[GetInterfaces]:
        r = []
        ns = {
            "isapi": "http://www.isapi.org/ver20/XMLSchema",
            "std-cgi": "http://www.std-cgi.com/ver20/XMLSchema",
            "hikvision": "http://www.hikvision.com/ver20/XMLSchema",
        }
        v = self.http.get("/ISAPI/System/Network/interfaces", use_basic=True)
        v = v.replace("\n", "")
        if "std-cgi" in v:
            ns["ns"] = ns["std-cgi"]
        elif "www.hikvision.com" in v:
            ns["ns"] = ns["hikvision"]
        else:
            ns["ns"] = ns["isapi"]
        root = ET.fromstring(v)
        # mac = self.scripts.get_chassis_id()[0]["first_chassis_mac"]
        for o in root:
            o_id_el = o.find("{{{}}}id".format(ns["ns"]))
            if o_id_el is None or o_id_el.text is None:
                continue
            o_id = o_id_el.text
            name = f"eth{o_id}"
            iface = {
                "name": name,
                "type": "physical",
                "admin_status": True,
                "oper_status": True,
                "hints": ["noc::interface::role::uplink"],
            }
            sub = {"name": name, "admin_status": True, "oper_status": True, "enabled_afi": []}
            try:
                v = self.http.get(f"/ISAPI/System/Network/interfaces/{o_id}/Link", use_basic=True)
                v = v.replace("\n", "")
                v = ET.fromstring(v)
                mac_el = v.find("{{{}}}MACAddress".format(ns["ns"]))
                mac = mac_el.text if mac_el is not None else None
            except HTTPError:
                mac = self.scripts.get_chassis_id()[0]["first_chassis_mac"]

            if mac:
                sub["mac"] = mac
                iface["mac"] = mac
            ip = o.find("{{{}}}IPAddress".format(ns["ns"]))
            if ip is None:
                iface["subinterfaces"] = [sub]
                r.append(iface)
                continue
            afi_el = ip.find("{{{}}}ipVersion".format(ns["ns"]))
            afi = afi_el.text if afi_el is not None else None
            if afi == "v4":
                if "IPv4" not in sub["enabled_afi"]:
                    sub["enabled_afi"].append("IPv4")
                addr_el = ip.find("{{{}}}ipAddress".format(ns["ns"]))
                mask_el = ip.find("{{{}}}subnetMask".format(ns["ns"]))
                if addr_el is not None and addr_el.text and mask_el is not None and mask_el.text:
                    ip_address = f"{addr_el.text}/{IPv4.netmask_to_len(mask_el.text)}"
                    sub["ipv4_addresses"] = [ip_address]
            if afi == "v6":
                if "IPv6" not in sub["enabled_afi"]:
                    sub["enabled_afi"].append("IPv6")
                addr_el = ip.find("{{{}}}ipAddress".format(ns["ns"]))
                mask_el = ip.find("ns:subnetMask", ns)
                if addr_el is not None and addr_el.text and mask_el is not None and mask_el.text:
                    ip_address = IPv6(
                        addr_el.text,
                        netmask=mask_el.text,
                    ).prefix_str
                    sub["ipv6_addresses"] = [ip_address]

            iface["subinterfaces"] = [sub]
            r.append(iface)

        return cast("list[GetInterfaces]", [{"interfaces": r}])
