# ---------------------------------------------------------------------
# ActionLog
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    BooleanField,
    DateTimeField,
    DictField,
    EnumField,
    IntField,
    StringField,
)

# NOC modules
from noc.core.fm.enum import ActionStatus, AlarmAction
from noc.models.types.alarmwatch import Effect


class ActionLog(EmbeddedDocument):
    """
    Attributes:
        status: Action Status
        action: Action type
        user: User for action
    """

    meta = {"strict": False}

    timestamp = DateTimeField(required=True)
    action: AlarmAction = EnumField(AlarmAction, required=True)
    key: str = StringField()
    # Message
    template: str | None = StringField(required=False)
    subject: str = StringField()
    # Status
    status: ActionStatus = EnumField(ActionStatus, default=ActionStatus.NEW)
    error: str | None = StringField()
    document_id = StringField()
    # Condition
    min_severity: int = IntField(default=0)
    time_pattern = StringField()
    alarm_ack = StringField()
    when = StringField(default="any")
    has_effect = EnumField(Effect, required=False)
    ex_effect = EnumField(Effect, required=False)
    stop_processing: bool = BooleanField(default=False)
    allow_fail: bool = BooleanField(default=False)
    repeat_num: int = IntField(default=0)
    # policy: GroupPolicy = EnumField(GroupPolicy, default=GroupPolicy.ROOT)
    # Approve flag (is user Approved Received Message)
    # Notification adapter for sender
    # User Actions
    user: int | None = IntField()
    tt_system: str | None = StringField()
    ctx = DictField()
