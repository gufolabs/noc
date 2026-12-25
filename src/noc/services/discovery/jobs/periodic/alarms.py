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
from noc.core.adapters.get_alarms import GetAlarms
from noc.core.fm.enum import EventSource
from noc.core.fm.event import Event, MessageType, Target, Var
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
        device_alarms = {str(cpe["id"]): cpe for cpe in result}
        # Publish every alarm reported by the device to the event pipeline.
        # The classifier deduplicates by event reference, so re-publishing
        # an already raised alarm is a no-op.
        for new_event in device_alarms.values():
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
            if "path" in raw_vars:
                if len(raw_vars["path"]) > 1 and raw_vars["path"][1]:
                    raw_vars["slot"] = raw_vars["path"][1]
                if len(raw_vars["path"]) > 2 and raw_vars["path"][2]:
                    raw_vars["interface"] = raw_vars["path"][2]
            self.raise_event(managed_object, raw_vars)

    @classmethod
    def find_cpe(cls, name, co_id=None):
        try:
            return ManagedObject.objects.get(name=name, controller=co_id)
        except ManagedObject.DoesNotExist:
            return None

    def raise_event(self, managed_object: ManagedObject, raw_vars: GetAlarms) -> None:
        """
        Publish a device alarm as a classifier event message.

        Args:
            managed_object: CPE (or the device itself when the CPE is
                not resolved) the alarm belongs to
            raw_vars: Alarm variables as returned by the get_alarms script
        """
        d = dt.datetime.strptime(raw_vars["ts"], "%Y-%m-%dT%H:%M:%S")
        ts = int(time.mktime(d.timetuple()))
        event = Event(
            ts=ts,
            target=Target(
                name=managed_object.name,
                address=managed_object.address,
                id=str(managed_object.id),
                pool=managed_object.pool.name if managed_object.pool else None,
            ),
            data=[Var(name=k, value=str(v)) for k, v in raw_vars.items()],
            type=MessageType(source=EventSource.OTHER),
        )
        self.logger.debug("Pub Event: %s", event)
        stream, partition = self.object.events_stream_and_partition
        self.service.publish(
            orjson.dumps(event.model_dump()),
            stream=stream,
            partition=partition,
        )
