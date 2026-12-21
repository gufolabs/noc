# ---------------------------------------------------------------------
# Convert legacy PoP links
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.models.layer import Layer
from noc.models.objectconnection import ObjectConnection


def fix() -> None:
    layer = Layer.get_by_code("conduits")
    for oc in ObjectConnection.objects.filter(type="conduits"):
        oc.layer = layer
        oc.save()
