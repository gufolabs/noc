# ---------------------------------------------------------------------
# AlarmItem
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


class AlarmItem(EmbeddedDocument):
    """
    Escalation affected items. First item it escalation leader
    Attributes:
        alarm: Alarm Id item
        status: Item status
    """

    meta = {"strict": False}

    alarm = ObjectIdField()
    # For requested Escalation by ManagedObject
    # managed_object_id: Int
    status = EnumField(ItemStatus, default=ItemStatus.NEW)
