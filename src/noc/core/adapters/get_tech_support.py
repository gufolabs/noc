# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.profile.base import BaseProfile
from noc.core.script.base import BaseScript


class GetTechSupportItem(TypedDict):
    """Tech-support file record.

    Attributes:
        name: file name
        section: tech-support section the file belongs to
    """

    name: Required[str]
    section: Required[str]


class IGetTechSupport(BaseInterface):
    """Tech-support dump."""

    returns = list[GetTechSupportItem] | str
    preview = "NOC.sa.managedobject.scripts.TextPreview"


class BaseGetTechSupport[Q: BaseProfile = BaseProfile](
    BaseScript[list[GetTechSupportItem] | str, Q]
):
    """Collect a tech-support dump from the device.

    Result is a list of files (name and section) or the raw text
    of the dump.
    """

    def execute(self, **kwargs: Any) -> list[GetTechSupportItem] | str:
        return super().execute(**kwargs)

    def execute_cli(self, **kwargs: Any) -> list[GetTechSupportItem] | str:
        msg = "execute_cli() is not implemented"
        raise NotImplementedError(msg)

    interface = IGetTechSupport
