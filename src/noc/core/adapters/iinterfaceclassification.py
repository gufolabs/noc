# ---------------------------------------------------------------------
# IInterfaceClassification --
#     Interface classification pyRule
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.interface.parameter import Parameter
from noc.core.profile.base import BaseProfile
from noc.core.script.base import BaseScript


class IInterfaceClassification(BaseInterface):
    """Interface classification."""

    # Interface instance
    interface = Parameter()
    # Interface profile name
    returns = None | str


class BaseInterfaceClassification[Q: BaseProfile = BaseProfile](BaseScript[None | str, Q]):
    """Base class for interface_classification scripts"""

    interface = IInterfaceClassification
