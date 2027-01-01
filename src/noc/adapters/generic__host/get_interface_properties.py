# ----------------------------------------------------------------------
# Generic.Host.get_interface_properties script
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from collections.abc import Callable, Iterable
from contextlib import suppress
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_interface_properties import (
    BaseGetInterfaceProperties,
    GetInterfaceProperties,
)
from noc.core.mac import MAC
from noc.core.mib import mib
from noc.core.validators import is_mac

from .profile import GenericHostProfile


class Script(BaseGetInterfaceProperties[GenericHostProfile]):
    name = "Generic.Host.get_interface_properties"
    cache = True
    requires = []

    MAX_REPETITIONS = 20
    MAX_GETNEXT_RETIRES = 0

    SNMP_NAME_TABLE = "IF-MIB::ifDescr"
    SNMP_MAC_TABLE = "IF-MIB::ifPhysAddress"
    SNMP_ADMIN_STATUS_TABLE = "IF-MIB::ifAdminStatus"
    SNMP_OPER_STATUS_TABLE = "IF-MIB::ifOperStatus"

    IGNORED_MACS = {
        "00:00:00:00:00:00",  # Empty MAC
        "00:01:02:03:04:00",  # Very Smart programmer
        "00:01:02:03:04:05",  # Very Smart+ programmer
        "FF:FF:FF:FF:FF:FF",  # Broadcast
    }

    def execute_snmp(
        self,
        interface=None,
        enable_ifindex: bool | None = False,
        enable_interface_mac: bool | None = False,
        enable_admin_status: bool | None = False,
        enable_oper_status: bool | None = False,
        **kwargs: Any,
    ) -> list[GetInterfaceProperties]:
        iter_tables = []
        ifindex = None
        iter_tables.append(self.iter_interface_ifindex(interface))
        if enable_interface_mac:
            iter_tables.append(self.iter_iftable("mac", mib[self.SNMP_MAC_TABLE], ifindex=ifindex))
        if enable_admin_status:
            iter_tables.append(
                self.iter_iftable(
                    "admin_status",
                    mib[self.SNMP_ADMIN_STATUS_TABLE],
                    ifindex=ifindex,
                    clean=self.clean_status,
                )
            )
        if enable_oper_status:
            iter_tables.append(
                self.iter_iftable(
                    "oper_status",
                    mib[self.SNMP_OPER_STATUS_TABLE],
                    ifindex=ifindex,
                    clean=self.clean_status,
                )
            )
        # Collect and merge results
        data = self.merge_tables(*tuple(iter_tables))
        # Format result
        result = []
        for ifindex in sorted(data):
            v = data[ifindex]
            if "name" not in v:
                continue
            item = {"interface": v["name"]}
            if enable_ifindex and "ifindex" in v:
                item["ifindex"] = v["ifindex"]
            if (
                enable_interface_mac
                and "mac" in v
                and is_mac(v["mac"])
                and not self.is_ignored_mac(MAC(v["mac"]))
            ):
                item["mac"] = v["mac"]
            if enable_admin_status and "admin_status" in v:
                item["admin_status"] = v["admin_status"]
            if enable_oper_status and "oper_status" in v:
                item["oper_status"] = v["oper_status"]
            result.append(item)
        return cast("list[GetInterfaceProperties]", result)

    def merge_tables(self, *args: Iterable | None) -> dict[int, dict[str, int | bool | str]]:
        """
        Merge iterables into single table
        """
        r = {}
        for iter_table in args:
            for key, ifindex, value in iter_table:
                if ifindex not in r:
                    r[ifindex] = {"ifindex": ifindex}
                r[ifindex][key] = value
        return r

    @staticmethod
    def clean_default(v):
        return v

    @staticmethod
    def clean_status(v):
        return v == 1

    def clean_ifname(self, v):
        return self.profile.convert_interface_name(v)

    def iter_iftable(
        self, key: str, oid: str, ifindex: int | None = None, clean: Callable | None = None
    ) -> Iterable[tuple[str, str | int]]:
        """
        Collect part of IF-MIB table.
        Args:
            oid: Base oid, either in numeric or symbolic form
            ifindex: Collect information for single interface only, if set
            clean: Cleaning function
        """
        clean = clean or self.clean_default
        if "::" in oid:
            oid = mib[oid]
        if ifindex:
            # Single interface
            v = self.snmp.get(f"{oid}.{ifindex}")
            with suppress(ValueError):
                yield key, ifindex, clean(v)
        else:
            # All interfaces
            for r_oid, v in self.snmp.getnext(
                oid,
                max_repetitions=self.get_max_repetitions(),
                max_retries=self.get_getnext_retires(),
            ):
                with suppress(ValueError):
                    yield key, int(r_oid.rsplit(".", 1)[1]), clean(v)

    def get_max_repetitions(self):
        return self.MAX_REPETITIONS

    def get_getnext_retires(self):
        return self.MAX_GETNEXT_RETIRES

    def get_interface_ifindex(self, name: str) -> int:
        """
        Get ifindex for given interface
        Raises:
            KeyError: if interface name is not found
        """
        for r_oid, v in self.snmp.getnext(
            mib[self.SNMP_NAME_TABLE],
            max_repetitions=self.get_max_repetitions(),
            max_retries=self.get_getnext_retires(),
        ):
            if self.profile.convert_interface_name(v) == name:
                return int(r_oid.rsplit(".", 1)[1])
        raise KeyError

    def iter_interface_ifindex(self, name: str):
        for key, ifindex, v in self.iter_iftable("name", mib[self.SNMP_NAME_TABLE]):
            if name and self.profile.convert_interface_name(v) != name:
                continue
            if not self.interface_filter(v):
                self.logger.info("Interface will be ignored: %s", v)
                continue
            yield "name", ifindex, v

    def is_ignored_mac(self, mac: MAC) -> bool:
        """
        Check if MAC address should be ignored
        Args:
            mac: Normalized MAC address
        Returns:
            True if MAC should be ignored
        """
        return mac in self.IGNORED_MACS or mac.is_multicast

    def interface_filter(self, interface: str) -> bool:
        """
        Check interface by name, False is ignored
        Args:
            interface: Interface name
        """
        return True
