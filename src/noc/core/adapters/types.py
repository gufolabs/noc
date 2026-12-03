# ----------------------------------------------------------------------
# Semantic interface contract types
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from typing import NewType

MAC = NewType("MAC", str)  # Canonical MAC address
IP = NewType("IP", str)  # Canonical IP address (v4 or v6)
IPv4 = NewType("IPv4", str)  # Canonical IPv4 address
IPv6 = NewType("IPv6", str)  # Canonical IPv6 address
IPv4Prefix = NewType("IPv4Prefix", str)  # IPv4 prefix (address/prefixlen)
IPv6Prefix = NewType("IPv6Prefix", str)  # IPv6 prefix (address/prefixlen)
Prefix = NewType("Prefix", str)  # IP prefix, v4 or v6
RD = NewType("RD", str)  # VPN Route Distinguisher
ASN = NewType("ASN", int)  # Autonomous System Number
IfName = NewType("IfName", str)  # Interface name, normalized by the profile
VLANID = NewType("VLANID", int)  # VLAN ID (1-4095)
VLANIDMap = NewType("VLANIDMap", str)  # VLAN range map string (e.g. "1-100")
OID = NewType("OID", str)  # SNMP object identifier
DateTime = NewType("DateTime", str)  # ISO-8601 formatted date-time
Discriminator = NewType("Discriminator", str)  # Cross discriminator
