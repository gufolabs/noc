# ---------------------------------------------------------------------
# Uptime report
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import datetime as dt
import logging

# Third-party modules
from mongoengine.document import Document
from mongoengine.fields import DateTimeField, IntField

# NOC modules
from noc.core.model.mixins.model_id.base import ModelIdMixin

from .managedobject import ManagedObject

logger = logging.getLogger(__name__)


class Reboot(ModelIdMixin, Document):
    meta = {
        "collection": "reboots",
        "strict": False,
        "auto_create_index": False,
        "indexes": ["ts", "object", ("object", "ts")],
    }
    _model_id = "fm.Reboot"

    object = IntField(required=True, null=False)
    ts = DateTimeField()  # Recovered time
    last = DateTimeField()  # Last up timestamp

    def __str__(self) -> str:
        return f"{int(self.object)}"

    @classmethod
    def register(
        cls,
        managed_object: ManagedObject,
        ts: dt.datetime | None = None,
        last: dt.datetime | None = None,
    ) -> None:
        """
        Register reboot.
        Populated via Uptime.register(...)
        Args:
            managed_object: Managed object reference
            ts: Recover time
            last: Last seen time
        """
        oid = managed_object.id
        ts = ts or dt.datetime.now()
        last = last or ts
        logger.debug("[%s] Register reboot at %s", managed_object.name, ts)
        cls._get_collection().insert_one({"object": oid, "ts": ts, "last": last})
        if managed_object.object_profile.box_discovery_on_system_start:
            managed_object.run_discovery(
                delta=managed_object.object_profile.box_discovery_system_start_delay
            )
