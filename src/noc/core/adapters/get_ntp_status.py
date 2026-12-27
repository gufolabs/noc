# ---------------------------------------------------------------------
# IGetNTPStatus interface
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from enum import StrEnum
from typing import Any, NotRequired, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.profile.base import BaseProfile
from noc.core.script.base import BaseScript

from .types import IP


class NtpStatus(StrEnum):
    """NTP peer statuses.

    Attributes:
        UNKNOWN: connection failed or sanity check not passed
        SANE: sanity check passed (RFC-1303)
        SELECTED: peer is selected for synchronization
        MASTER: peer is master
    """

    UNKNOWN = "unknown"
    SANE = "sane"
    SELECTED = "selected"
    MASTER = "master"


class GetNTPStatus(TypedDict, total=False):
    """NTP peer (association) status.

    Attributes:
        name: optional association name
        address: peer address
        stratum: NTP stratum
        version: optional NTP protocol version
        ref_id: reference label (clock source, e.g. "GPS", RFC-5906)
        is_synchronized: true if synchronized
        status: peer status (NtpStatus)
    """

    name: NotRequired[str]
    address: Required[IP]
    stratum: Required[int]
    version: NotRequired[int]
    ref_id: NotRequired[str]
    is_synchronized: Required[bool]
    status: Required[NtpStatus]


class IGetNTPStatus(BaseInterface):
    """NTP peer (association) status"""

    returns = list[GetNTPStatus]


class BaseGetNTPStatus[Q: BaseProfile = BaseProfile](BaseScript[list[GetNTPStatus], Q]):
    """Get NTP (Network Time Protocol) peer status.

    Result is a list of NTP associations with stratum, reference
    source, selection state and synchronization flag.
    """

    def execute(self, **kwargs: Any) -> list[GetNTPStatus]:
        return super().execute(**kwargs)

    def execute_cli(self, **kwargs: Any) -> list[GetNTPStatus]:
        msg = "execute_cli() is not implemented"
        raise NotImplementedError(msg)

    def execute_snmp(self, **kwargs: Any) -> list[GetNTPStatus]:
        msg = "execute_snmp() is not implemented"
        raise NotImplementedError(msg)

    interface = IGetNTPStatus
