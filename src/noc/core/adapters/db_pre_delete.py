# ---------------------------------------------------------------------
# IDBPreDelete
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.interface.parameter import Parameter, SubclassOfParameter


class IDBPreDelete(BaseInterface):
    """Pre-CMDB-delete database hook."""

    model = SubclassOfParameter("Model")
    instance = Parameter()
