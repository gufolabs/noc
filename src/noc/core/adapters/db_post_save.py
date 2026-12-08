# ---------------------------------------------------------------------
# IDBPostSave
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.interface.parameter import BooleanParameter, Parameter, SubclassOfParameter


class IDBPostSave(BaseInterface):
    """Post-CMDB-save database hook."""

    model = SubclassOfParameter("Model")
    instance = Parameter()
    created = BooleanParameter()
