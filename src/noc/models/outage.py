# ---------------------------------------------------------------------
# Outage report
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import datetime as dt

# Third-party modules
from mongoengine.document import Document
from mongoengine.fields import DateTimeField, IntField

# NOC modules
from noc.core.model.mixins.model_id.base import ModelIdMixin


class Outage(ModelIdMixin, Document):
    meta = {
        "collection": "outages",
        "strict": False,
        "auto_create_index": False,
        "indexes": ["object", ("object", "-start")],
    }
    _model_id = "fm.Outage"

    object = IntField(required=True, null=False)
    start = DateTimeField()
    stop = DateTimeField()  # None for active outages

    def __str__(self) -> str:
        return f"{int(self.object)}"

    @property
    def is_active(self) -> bool:
        return self.stop is None

    @classmethod
    def register_outage(cls, object, status, ts=None) -> None:
        """
        Change current outage status
        Args:
            object: Managed Object
            status: True - if object is down, False - otherwise
            ts: Effective event timestamp. None for current time
        """
        ts = ts or dt.datetime.now()
        col = Outage._get_collection()
        lo = col.find_one(
            {"object": object.id, "start": {"$lte": ts}},
            {"_id": 1, "stop": 1},
            sort=[("object", 1), ("start", -1)],
        )
        if not status and lo and not lo.get("stop"):
            # Close interval
            col.update_many({"_id": lo["_id"]}, {"$set": {"stop": ts}})
        elif status and (not lo or lo.get("stop")):
            # New outage
            col.insert_one({"object": object.id, "start": ts, "stop": None})
