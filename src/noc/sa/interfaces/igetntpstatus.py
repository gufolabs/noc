# ---------------------------------------------------------------------
# IGetNTPStatus interface
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from enum import StrEnum
from typing import NotRequired, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface

from .types import IP


class NtpStatus(StrEnum):
    """NTP peer statuses"""

    UNKNOWN = "unknown"
    SANE = "sane"
    SELECTED = "selected"
    MASTER = "master"


class GetNTPStatus(TypedDict, total=False):
    name: NotRequired[str]
    address: Required[IP]
    stratum: Required[int]
    version: NotRequired[int]
    ref_id: NotRequired[str]
    is_synchronized: Required[bool]
    status: Required[NtpStatus]


class IGetNTPStatus(BaseInterface):
    """

    * name - optional association name
    * address - address
    * stratum - NTP stratum
    * version - optional NTP protocol version
    * status - one of:
        * unknown - connection failed or sanity check not passed
        * sane - sanity check passed (RFC-1303)
        * selected - peer is selected for synchronization
        * master - peer is master
    * is_synchronized - true, if synchronized
    * ref_id - reference label (i.e. `GPS`). See RFC-5906 for valid clock sources.
    """

    returns = list[GetNTPStatus]
