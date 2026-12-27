# ---------------------------------------------------------------------
# IGetSLAProbe
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from enum import StrEnum
from typing import Annotated, Any, NotRequired, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.interface.schema import Labels, defaults
from noc.core.profile.base import BaseProfile
from noc.core.script.base import BaseScript


class ProbeType(StrEnum):
    """SLA probe types (IGetSLAProbes "type" field).

    Attributes:
        ICMP_ECHO: ICMP echo
        PATH_JITTER: path (MPLS TE) jitter
        UDP_JITTER: UDP jitter
        UDP_ECHO: UDP echo
        TCP_CONNECT: TCP connect
        HTTP_GET: HTTP GET
        DNS: DNS query
        FTP: FTP
        DHCP: DHCP
        OWAMP: One-Way Active Measurement Protocol
        TWAMP: Two-Way Active Measurement Protocol
    """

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
    """SLA probe definition.

    Attributes:
        group: probe group name (owner for IOS, probe name for JUNOS, etc.)
        name: probe name (pair of name and group must be unique per object)
        description: probe description
        status: enabled
        vrf: VRF name
        tos: IP TOS/DSCP value
        type: probe type (ProbeType)
        target: probe target (address or URL, depending on type)
        hw_timestamp: hardware timestamps usage
        tags: additional tags
    """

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
    """SLA probe definitions"""

    returns = list[GetSLAProbes]


class BaseGetSLAProbes[Q: BaseProfile = BaseProfile](BaseScript[list[GetSLAProbes], Q]):
    """Get SLA probe definitions.

    Result is a list of SLA probes configured on the device
    (type, target, group, status). Discovery syncs SLA probes
    from the result.
    """

    def execute(self, **kwargs: Any) -> list[GetSLAProbes]:
        return super().execute(**kwargs)

    def execute_cli(self, **kwargs: Any) -> list[GetSLAProbes]:
        msg = "execute_cli() is not implemented"
        raise NotImplementedError(msg)

    def execute_snmp(self, **kwargs: Any) -> list[GetSLAProbes]:
        msg = "execute_snmp() is not implemented"
        raise NotImplementedError(msg)

    interface = IGetSLAProbes
