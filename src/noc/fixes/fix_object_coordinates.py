# ---------------------------------------------------------------------
# Set object coordinates according to data
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.models.object import Object


def fix() -> None:
    for d in Object._get_collection().find(
        {"data": {"$elemMatch": {"interface": "geopoint", "attr": "x"}}}, {"_id": 1}
    ):
        o = Object.get_by_id(d["_id"])
        if o is None:
            continue
        o.save()
