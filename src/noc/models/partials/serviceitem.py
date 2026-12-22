# ---------------------------------------------------------------------
# ServiceItem
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    EnumField,
    ObjectIdField,
)

# NOC modules
from noc.core.fm.enum import ItemStatus
from noc.models.types.servicestatus import Status


class ServiceItem(EmbeddedDocument):
    """
    Escalation affected items. First item it escalation leader
    Attributes:
        alarm: Alarm Id item
        status: Item status
    """

    meta = {"strict": False}

    service = ObjectIdField()
    service_status: Status = EnumField(Status)
    # managed_object_id: Int
    status = EnumField(ItemStatus, default=ItemStatus.NEW)
