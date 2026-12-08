# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, NotRequired, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.profile.base import BaseProfile
from noc.core.script.base import BaseScript

from .types import MAC, IPv4


class GetDot11AssociationsItem(TypedDict, total=False):
    """802.11 (WiFi) client association record.

    Attributes:
        mac: client MAC address
        ip: client IP address
    """

    mac: Required[MAC]
    ip: NotRequired[IPv4]


class IGetDot11Associations(BaseInterface):
    """802.11 (WiFi) client associations."""

    returns = list[GetDot11AssociationsItem]


class BaseGetDot11Associations[Q: BaseProfile = BaseProfile](
    BaseScript[list[GetDot11AssociationsItem], Q]
):
    """Get 802.11 (WiFi) client associations.

    Result is a list of associated wireless clients (MAC, IP).
    """

    def execute(self, **kwargs: Any) -> list[GetDot11AssociationsItem]:
        return super().execute(**kwargs)

    interface = IGetDot11Associations
