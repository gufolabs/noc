# ---------------------------------------------------------------------
# Remove duplicated job documents from scheduler collections
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.mongo.connection import get_db
from noc.core.scheduler.job import Job
from noc.core.scheduler.scheduler import CALLJOB_JCLS, Scheduler


def fix() -> None:
    db = get_db()
    names = [n for n in db.list_collection_names() if n.startswith(Scheduler.COLLECTION_BASE)]
    print(f"Found [{len(names)}] scheduler collections")
    for name in sorted(names):
        print(f"\ncollection [{name}] ...")
        c = db[name]
        if not c.count_documents({}):
            continue
        # CallJob documents are excluded from the unique (jcls, key) index and
        # are not considered here. Documents with null/missing key (system jobs
        # submitted without a key) are grouped as one and deduplicated too, as
        # Mongo treats them as equal in the unique index.
        groups = list(
            c.aggregate(
                [
                    {"$match": {Job.ATTR_CLASS: {"$ne": CALLJOB_JCLS}}},
                    {"$sort": {Job.ATTR_TS: -1, "_id": -1}},
                    {
                        "$group": {
                            "_id": {
                                Job.ATTR_CLASS: f"${Job.ATTR_CLASS}",
                                Job.ATTR_KEY: f"${Job.ATTR_KEY}",
                            },
                            "id": {"$first": "$_id"},
                            "n": {"$sum": 1},
                        }
                    },
                ]
            )
        )
        dupes = [g for g in groups if g["n"] > 1]
        if not dupes:
            print(f"collection [{name}] has no duplicates")
            continue
        keep_ids = [g["id"] for g in dupes]
        # Key missing in the group id means the group is the null/missing-key one;
        # a query on key: None matches both missing and null values.
        or_ = [
            {Job.ATTR_CLASS: g["_id"][Job.ATTR_CLASS], Job.ATTR_KEY: g["_id"].get(Job.ATTR_KEY)}
            for g in dupes
        ]
        r = c.delete_many(
            {
                Job.ATTR_CLASS: {"$ne": CALLJOB_JCLS},
                "$or": or_,
                "_id": {"$nin": keep_ids},
            }
        )
        print(f"collection [{name}] removed [{r.deleted_count}] duplicate documents")
