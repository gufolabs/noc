# ---------------------------------------------------------------------
# IGetAlarms - interface to query alarm device table
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from datetime import datetime
from typing import Annotated, Any, NotRequired, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.interface.schema import defaults

from .types import DateTime


class GetAlarms(TypedDict, total=False):
    ts: Required[Annotated[DateTime, defaults(ts=datetime.now())]]
    id: Required[str]
    path: NotRequired[list[str]]
    vendor_code: Required[str]
    message: Required[str]
    attributes: NotRequired[dict[str, Any]]


class IGetAlarms(BaseInterface):
    """
    * ts -
    * id - local device alarm id, if empty - generate by hash on timestamp and path and vendor_code
    * path - list component (chassis, slot, interface) affected alarm. Example:
      CPE - [<CPE_ID>],
      CPE Interface - [<CPE_ID>, "", "Gi 1/2"],
      CPE Slot Interface - [<CPE_ID>, "Slot1", "Gi 1/2"],
      Interface - ["", "", Gi 1/2"],
      Slot Interface - ["", "Slot1", "Gi 1/2"]
    * vendor_code - local AlarmClass on device
    * message - Full alarm message
    * attributes - additional sctructured vars on alarm
    """

    returns = list[GetAlarms]
