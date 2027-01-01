# ---------------------------------------------------------------------
# ObjectStatus
# Updated by SAE according to ping check changes
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import datetime as dt
from threading import Lock

# Third-party modules
import cachetools
from mongoengine.document import Document
from mongoengine.fields import BooleanField, DateTimeField, IntField
from pymongo import ReadPreference, UpdateOne

# NOC modules
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.service.loader import get_service

from .outage import Outage

id_lock = Lock()


class ObjectStatus(ModelIdMixin, Document):
    meta = {
        "collection": "object_status",
        "strict": False,
        "auto_create_index": False,
        "indexes": ["object", "status"],
    }
    _model_id = "sa.ObjectStatus"
    # Object id
    object = IntField(required=True, unique=True)
    # True - object is Up
    # False - object is Down
    status = BooleanField()
    # Last update
    last = DateTimeField()

    _failed_object_cache = cachetools.TTLCache(maxsize=10, ttl=60)

    def __str__(self) -> str:
        return f"{self.object}: {self.status}"

    @classmethod
    def get_status(cls, object) -> bool:
        d = (
            ObjectStatus._get_collection()
            .with_options(
                read_preference=ReadPreference.SECONDARY_PREFERRED,
            )
            .find_one({"object": object.id})
        )
        if d:
            return d["status"]
        return True

    @classmethod
    @cachetools.cached(_failed_object_cache, lock=id_lock)
    def get_failed_objects(cls) -> set[int]:
        r = next(
            ObjectStatus._get_collection().aggregate(
                [
                    {"$match": {"status": False}},
                    {"$group": {"_id": 1, "objects": {"$push": "$object"}}},
                ]
            ),
            None,
        )
        if not r:
            return set()
        return set(r["objects"])

    @classmethod
    def is_failed(cls, oid: int) -> bool:
        """
        Check Object status is failed
        Args:
            oid: Object Id
        """
        return oid in cls.get_failed_objects()

    @classmethod
    def get_last_status(cls, object) -> tuple[bool | None, dt.datetime | None]:
        """
        Returns last registred status and update time
        Args:
            object: Managed Object id
        Returns:
            last status, last update or None
        """
        d = ObjectStatus._get_collection().find_one({"object": object.id})
        if d:
            return d["status"], d.get("last")
        return None, None

    @classmethod
    def get_statuses(cls, objects: list[int]) -> dict[int, bool]:
        """
        Returns a map of object id -> status
        for a list od object ids
        """
        s = {}
        c = cls._get_collection()
        while objects:
            chunk, objects = objects[:500], objects[500:]
            for d in c.find({"object": {"$in": chunk}}):
                s[d["object"]] = d["status"]
        return s

    @classmethod
    def set_status(cls, object, status, ts=None) -> bool:
        """
        Update object status
        Args:
            object: Managed Object instance
            status: New status
            ts: Status change timestamp
        Returns:
            True, if status has been changed, False - out-of-order update
        """
        ts = ts or dt.datetime.now()
        coll = ObjectStatus._get_collection()
        # Update naively
        # Must work in most cases
        # find_and_modify returns old document or None for upsert
        r = coll.find_one_and_update(
            {"object": object.id}, update={"$set": {"status": status, "last": ts}}, upsert=True
        )
        if not r:
            # Setting status for first time
            # Work complete
            return True
        if r["last"] > ts:
            # Oops, out-of-order update
            # Restore correct state
            coll.update_one({"object": object.id}, {"status": r["status"], "last": r["last"]})
            return False
        if r["status"] != status:
            # Status changed
            Outage.register_outage(object, not status, ts=ts)
        return True

    @classmethod
    def update_status_bulk(cls, statuses: list[tuple[int, bool, int | None]]) -> None:
        """
        Update statuses bulk
        """
        from .managedobject import ManagedObject

        now = dt.datetime.now()
        coll = ObjectStatus._get_collection()

        bulk = []
        outages: list[tuple[int, dt.datetime, dt.datetime]] = []
        # Getting current status
        cs = {
            x["object"]: {"status": x["status"], "last": x.get("last")}
            for x in coll.find({"object": {"$in": [x[0] for x in statuses]}})
        }
        for oid, status, ts_ in statuses:
            ts: int | dt.datetime = ts_ or now
            if oid not in cs or (cs[oid]["status"] != status and cs[oid]["last"] <= ts):
                bulk.append(
                    UpdateOne(
                        {"object": oid}, {"$set": {"status": status, "last": ts}}, upsert=True
                    )
                )
                if status and oid in cs:
                    last = cs[oid]["last"]
                    if last is not None:
                        outages.append(
                            (
                                oid,
                                last,
                                dt.datetime.fromtimestamp(ts, tz=dt.UTC)
                                if isinstance(ts, int)
                                else ts,
                            )
                        )
                cs[oid] = {"status": status, "last": ts}
            elif oid in cs and cs[oid]["last"] > ts:
                # Oops, out-of-order update
                # Restore correct state
                pass
        if not bulk:
            return
        coll.bulk_write(bulk, ordered=True)
        svc = get_service()
        # Send outages
        for out in outages:
            # Sent outages
            oid, start, stop = out
            mo = ManagedObject.get_by_id(oid)
            if mo is None:
                continue
            svc.register_metrics(
                "outages",
                [
                    {
                        "date": now.date().isoformat(),
                        "ts": now.replace(microsecond=0).isoformat(),
                        "managed_object": mo.bi_id,
                        "start": start.replace(microsecond=0).isoformat(),
                        "stop": stop.replace(microsecond=0).isoformat(),
                        "administrative_domain": mo.administrative_domain.bi_id,
                    }
                ],
                key=mo.bi_id,
            )
