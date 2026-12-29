# ---------------------------------------------------------------------
# Update ObjectUplink
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from collections.abc import Iterator

# Third-party modules
import progressbar

# NOC modules
from noc.core.topology.map.segment import SegmentTopology
from noc.models.managedobject import ManagedObject
from noc.models.networksegment import NetworkSegment

BATCH_SIZE = 5000


def iter_ids_batch() -> Iterator[NetworkSegment]:
    match = {}
    while True:
        cursor = (
            NetworkSegment._get_collection()
            .find(match, {"_id": 1}, no_cursor_timeout=True)
            .sort("_id")
            .limit(BATCH_SIZE)
        )
        d = [d["_id"] for d in cursor]
        if not d:
            break
        yield from NetworkSegment.objects.filter(id__in=d).timeout(False)
        # if match and match["_id"]["$gt"] == d[-1]:
        #     break
        match = {"_id": {"$gt": d[-1]}}


def fix() -> None:
    max_value = NetworkSegment._get_collection().estimated_document_count()
    for ns in progressbar.progressbar(iter_ids_batch(), max_value=max_value):
        try:
            st = SegmentTopology(ns)
            ManagedObject.update_uplinks(st.iter_uplinks())
        except Exception as e:
            print(f"[{ns.name}] {e}")
