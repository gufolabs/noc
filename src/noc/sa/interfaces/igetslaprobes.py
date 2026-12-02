# ---------------------------------------------------------------------
# IGetSLAProbe
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from enum import StrEnum
from typing import Annotated, NotRequired, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.interface.schema import Labels, defaults


class ProbeType(StrEnum):
    """SLA probe types (IGetSLAProbes "type" field)"""

    ICMP_ECHO = "icmp-echo"
    PATH_JITTER = "path-jitter"
    UDP_JITTER = "udp-jitter"
    UDP_ECHO = "udp-echo"
    TCP_CONNECT = "tcp-connect"
    HTTP_GET = "http-get"
    DNS = "dns"
    FTP = "ftp"
    DHCP = "dhcp"
    OWAMP = "owamp"
    TWAMP = "twamp"


class GetSLAProbes(TypedDict, total=False):
    group: Required[Annotated[str, defaults(group="")]]
    name: Required[str]
    description: NotRequired[str]
    status: Required[Annotated[bool, defaults(status=True)]]
    vrf: NotRequired[str]
    tos: NotRequired[int]
    type: Required[ProbeType]
    target: Required[str]
    hw_timestamp: Required[Annotated[bool, defaults(hw_timestamp=False)]]
    tags: NotRequired[Annotated[list[str], Labels(default_scope="noc::sla::tag")]]


class IGetSLAProbes(BaseInterface):
    """
    name: Probe name. Pair of (<name>, <group>) must be unique per object
    description: Probe description
    type: Probe type
    target: Probe target, i.e address or URL depending on probe
    hw_timestamp: Hardware timestamps usage
    group: Name of group of probes (owner for IOS, probe name for JUNOS etc)
    tags: Additional tags
    """

    returns = list[GetSLAProbes]
