# ----------------------------------------------------------------------
# Alarms Check
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import datetime as dt
import time

# Third-party modules
import orjson

# NOC modules
from noc.models.managedobject import ManagedObject
from noc.services.discovery.jobs.base import DiscoveryCheck


class AlarmsCheck(DiscoveryCheck):
    """
    CPE alarm discovery
    """

    name = "alarms"

    required_script = "get_alarms"

    def handler(self) -> None:
        self.logger.info("Checking Alarm CPEs")
        result = self.object.scripts.get_alarms()
        # Collapse duplicates by device alarm id
        objcet_alarms = {str(cpe["id"]): cpe for cpe in result}
        # Publish every alarm reported by the device to the event pipeline.
        # The classifier deduplicates by event reference, so re-publishing
        # an already raised alarm is a no-op.
        for new_event in objcet_alarms.values():
            if "path" in new_event:
                managed_object = self.find_cpe(new_event["path"][0], self.object.id)
                if not managed_object:
                    managed_object = self.object
                    self.logger.warning(
                        "No object %s for alarm: \n%s",
                        new_event["path"][0],
                        new_event,
                    )
            else:
                managed_object = self.object
            raw_vars = new_event
            if len(raw_vars["path"]) > 1 and raw_vars["path"][1]:
                raw_vars["slot"] = raw_vars["path"][1]
            if len(raw_vars["path"]) > 2 and raw_vars["path"][2]:
                raw_vars["interface"] = raw_vars["path"][2]
            self.raise_event(managed_object.id, managed_object.pool.name, raw_vars)

    @classmethod
    def find_cpe(cls, name, co_id=None):
        try:
            return ManagedObject.objects.get(name=name, controller=co_id)
        except ManagedObject.DoesNotExist:
            return None

    def raise_event(self, mo_id, pool_name, raw_vars) -> None:
        d = dt.datetime.strptime(raw_vars["ts"], "%Y-%m-%dT%H:%M:%S")
        ts = time.mktime(d.timetuple())
        msg = {"ts": ts, "object": mo_id, "source": "other", "data": raw_vars}
        self.logger.debug("Pub Event: %s", msg)
        stream, partition = self.object.events_stream_and_partition
        self.service.publish(
            orjson.dumps(msg),
            stream=stream,
            partition=partition,
        )
