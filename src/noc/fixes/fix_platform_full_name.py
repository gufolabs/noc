# ----------------------------------------------------------------------
# Fix platform.full_name
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from pymongo import UpdateOne

# NOC modules
from noc.core.mongo.connection import get_db


def fix() -> None:
    # Initialize with distinct values
    coll = get_db()["platforms"]
    bulk = [
        UpdateOne({"_id": d["_id"]}, {"$set": {"full_name": str(d["_id"])}})
        for d in coll.find({"full_name": {"$exists": False}}, {"_id": 1})
    ]
    if bulk:
        coll.bulk_write(bulk)
    fix_full_name()


def fix_full_name() -> None:
    # NOC modules
    from noc.inv.models.platform import Platform

    for p in Platform.objects.all():
        p.save()
