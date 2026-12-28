# ---------------------------------------------------------------------
# Generic.Host.get_chassis_id
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules

# Python modules
from contextlib import suppress
from typing import Any

# NOC modules
from noc.core.adapters.get_chassis_id import BaseGetChassisID
from noc.core.mac import MAC
from noc.core.mib import mib
from noc.core.snmp.error import SNMPError
from noc.core.snmp.render import render_mac

from .profile import GenericHostProfile


class Script(BaseGetChassisID[GenericHostProfile]):
    name = "Generic.Host.get_chassis_id"
    cache = True
    # OIDS to get MACs via SNMP GET
    # capability -> [oid, ...]
    SNMP_GET_OIDS: dict[str, list[str]] = {
        "SNMP": [mib["BRIDGE-MIB::dot1dBaseBridgeAddress", 0], mib["LLDP-MIB::lldpLocChassisId", 0]]
    }
    # OIDS to get MACs via SNMP GETNEXT request
    # capability -> [oid, ...]
    SNMP_GETNEXT_OIDS: dict[str, list[str]] = {}
    IGNORED_MACS = {
        "00:00:00:00:00:00",  # Empty MAC
        "00:01:02:03:04:00",  # Very Smart programmer
        "00:01:02:03:04:05",  # Very Smart+ programmer
        "00:02:03:04:05:06",  # Ubiquity Programmers
        "00:AA:BB:CC:DD:13",
        "06:00:00:00:00:80",
        "FF:FF:FF:FF:FF:FF",  # Broadcast
    }

    def snmp_safe(self, oids):
        r = {}
        for k, v in oids.items():
            try:
                r.update(
                    self.snmp.get(
                        {k: v}, display_hints={mib["LLDP-MIB::lldpLocChassisId", 0]: render_mac}
                    )
                )
            except SNMPError:
                continue
        return r

    def execute_snmp(self, **kwargs: Any):
        macs = set()
        # Process SNMP GET
        oids = self.get_snmp_get_oids()
        if oids:
            r = self.snmp_safe(dict(zip(oids, oids)))
            for k in r:
                v = r[k]
                if v:
                    with suppress(ValueError):
                        macs.add(MAC(v))
        # Process SNMP GETNEXT requests
        oids = self.get_snmp_getnext_oids()
        with suppress(SNMPError):
            for oid in oids:
                for k, v in self.snmp.getnext(oid):
                    if v:
                        with suppress(ValueError):
                            macs.add(MAC(v))
        # Filter and convert macs
        r = [
            {"first_chassis_mac": mac, "last_chassis_mac": mac}
            for mac in sorted(macs)
            if not self.is_ignored_mac(mac)
        ]
        if not r:
            raise NotImplementedError
        return r

    def get_oids_by_caps(self, oids_map):
        """
        Process caps -> [oid, ...] mappings
        """
        oids = set()
        for cap in oids_map:
            if cap in self.capabilities:
                oids.update(oids_map[cap])
        return list(oids)

    def get_snmp_get_oids(self):
        """
        Get list of SNMP GET oids to request MAC addresses.
        Can be overriden
        """
        return self.get_oids_by_caps(self.SNMP_GET_OIDS)

    def get_snmp_getnext_oids(self):
        """
        Get list of SNMP GET oids to request MAC addresses.
        Can be overriden
        """
        return self.get_oids_by_caps(self.SNMP_GETNEXT_OIDS)

    def is_ignored_mac(self, mac):
        """
        Check if MAC address should be ignored
        Args:
            mac: Normalized MAC address
        Returns:
            True if MAC should be ignored
        """
        return mac in self.IGNORED_MACS or mac.is_multicast
