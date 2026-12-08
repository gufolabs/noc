# ---------------------------------------------------------------------
# IDBPostDelete
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.interface.parameter import Parameter, SubclassOfParameter


class IDBPostDelete(BaseInterface):
    """Post-CMDB-delete database hook."""

    model = SubclassOfParameter("Model")
    instance = Parameter()
