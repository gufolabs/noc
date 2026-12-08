# ---------------------------------------------------------------------
# IGetVerson interface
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


class GetVersion(TypedDict, total=False):
    """Script result: device identity and software version.

    Attributes:
        vendor: Vendor name, e.g. "Cisco"
        platform: Platform/model name, e.g. "IOSv"
        version: Software version string
        image: System image filename
        attributes: Vendor-specific data (serial number, uptime, etc.)
    """

    vendor: Required[str]
    platform: Required[str]
    version: Required[str]
    image: NotRequired[str]
    attributes: NotRequired[dict[str, object]]


class IGetVersion(BaseInterface):
    """Device version information."""

    returns = GetVersion


class BaseGetVersion[Q: BaseProfile = BaseProfile](BaseScript[GetVersion, Q]):
    """Get device identity and software version.

    Result is cached (self.version) and used for version-based
    matching. Discovery syncs vendor, platform, firmware and
    firmware policy from the result.
    """

    def execute(self, **kwargs: Any) -> GetVersion:
        return super().execute(**kwargs)

    interface = IGetVersion
