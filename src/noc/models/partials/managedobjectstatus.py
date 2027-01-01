# ----------------------------------------------------------------------
# ManagedObjectStatus
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import datetime as dt

# Third-party modules
from django.db.models import CASCADE, BooleanField, DateTimeField, ForeignKey

# NOC modules
from noc.core.model.base import NOCModel
from noc.core.model.decorator import on_save
from noc.core.model.mixins.model_id.base import ModelIdMixin

from ..managedobject import ManagedObject, logger
from ..pool import Pool


@on_save
class ManagedObjectStatus(ModelIdMixin, NOCModel):
    """
    Attributes:
        last: Last update Time
        managed_object: Managed Object
    """

    class Meta:
        db_table = "managedobjectstatus"
        app_label = "sa"

    _model_id = "sa.ManagedObjectStatus"

    managed_object = ForeignKey(ManagedObject, on_delete=CASCADE, primary_key=True)
    status = BooleanField(default=False)
    last = DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"{self.managed_object}: {self.status}"

    @classmethod
    def get_last_status(cls, o) -> tuple[bool | None, dt.datetime | None]:
        """
        Returns last registered status and update time
        Args:
            o: Managed Object
        Returns:
            last status, last update or None
        """
        # Third-party modules
        from django.db import connection as pg_connection

        with pg_connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT status, last
                FROM managedobjectstatus
                WHERE managed_object_id = %s
                """,
                [o.id],
            )
            r = cursor.fetchone()
            if r:
                return r
        return None, None

    @classmethod
    def set_status(cls, object, status, ts=None) -> None:
        """
        Update object status
        Args:
            object: Managed Object instance
            status: New status
            ts: Status change timestamp
        Returns:
            True, if status has been changed, False - out-of-order update
        """
        cls.update_status_bulk([(object.id, status, ts)])

    @classmethod
    def update_status_bulk(
        cls,
        statuses: list[tuple[int, bool, dt.datetime | None]],
        update_jobs: bool = False,
    ) -> None:
        """
        Update statuses bulk
        Args:
            statuses: Statuses bulk
            update_jobs: Suspend ManagedObject jobs
        """
        # Python modules
        from collections import defaultdict

        # Third-party modules
        from django.db import connection as pg_connection

        # NOC modules
        from noc.core.dbutil import execute_values
        from noc.core.scheduler.scheduler import Scheduler
        from noc.core.service.loader import get_service

        now = dt.datetime.now()
        bulk = {}
        outages: list[tuple[int, dt.datetime, dt.datetime]] = []
        # Getting current status
        # Getting current status
        cs = {}
        with pg_connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT id, os.status, os.last, mo.pool
                FROM managedobject AS mo
                LEFT JOIN managedobjectstatus AS os ON mo.id = os.managed_object_id
                WHERE id = ANY(%s::INT[])
                """,
                [[x[0] for x in statuses]],
            )
            for o, status, last, pool in cursor:
                pool = Pool.get_by_id(pool)
                cs[o] = {"status": status, "last": last, "pool": pool.name if pool else None}
        # Processed new statuses
        suspended_jobs = defaultdict(list)  # Pool - ids
        for oid, status, ts in statuses:
            if oid not in cs:
                logger.error("Unknown object id: %s", oid)
                continue
            ts = (ts or now).replace(microsecond=0, tzinfo=None)
            if cs[oid]["status"] is None or cs[oid]["status"] != status:
                if not cs[oid]["last"]:
                    # Unknown state, from migration?
                    pass
                elif cs[oid]["last"] > ts:
                    # Oops, out-of-order update
                    # Restore correct state
                    continue
                bulk[oid] = (oid, status, ts)  # Only last status
                if update_jobs:
                    suspended_jobs[(cs[oid]["pool"], status)].append(oid)
                # Update job timestamp to next, Add when outage was closed (device up)
                if cs[oid]["last"] and status and ts is not None:
                    outages.append((oid, cs[oid]["last"], ts))
                cs[oid].update({"status": status, "last": ts})
        if not bulk:
            return
        # Add/Remove suspended Jobs
        # Ensure First Avail - check job
        # Save statuses to db
        with pg_connection.cursor() as cursor:
            execute_values(
                cursor,
                """
                INSERT INTO managedobjectstatus as os (managed_object_id, status, last) VALUES %s
                ON CONFLICT (managed_object_id) DO UPDATE SET status = EXCLUDED.status, last = EXCLUDED.last
                WHERE os.status != EXCLUDED.status and (os.last < EXCLUDED.last or os.last is Null)
                """,
                list(bulk.values()),
                page_size=500,
            )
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
        for (pool, status), keys in suspended_jobs.items():
            sc = Scheduler("discovery", pool=pool)
            sc.suspend_keys(keys, suspend=not status)
