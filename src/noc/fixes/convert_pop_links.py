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
    for d in ObjectConnection._get_collection().find({"data.level": {"$exists": True}}):
        layer = Layer.get_by_code(f"pop_links{int(d['data']['level'] // 10)}")
        if layer is None:
            continue
        oc = ObjectConnection.objects.filter(id=d["_id"]).first()
        if oc is None:
            continue
        oc.layer = layer
        oc.save()
