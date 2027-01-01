# ---------------------------------------------------------------------
# EscalationItem
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    BooleanField,
    IntField,
    ReferenceField,
    StringField,
)

# NOC modules
from noc.core.fm.enum import AlarmAction
from noc.core.fm.request import ActionConfig
from noc.core.mongo.fields import ForeignKeyField
from noc.core.tt.types import EscalationMember

from ..alarmseverity import AlarmSeverity
from ..notificationgroup import NotificationGroup
from ..template import Template
from ..timepattern import TimePattern
from ..ttsystem import TTSystem
from ..user import User


class EscalationItem(EmbeddedDocument):
    """
    Escalation chain step config
    Attributes:
        delay: step start after start escalation time
    """

    meta = {"strict": False}
    # Delay part
    delay = IntField(min_value=0)
    # Processed condition
    alarm_ack = StringField(
        choices=[
            ("ack", "Alarm Acknowledge"),
            ("nack", "Alarm not Acknowledge"),
            ("any", "Any Acknowledge"),
        ],
        default="any",
    )
    time_pattern: TimePattern = ForeignKeyField(TimePattern)
    min_severity: AlarmSeverity = ReferenceField(AlarmSeverity)
    template: Template = ForeignKeyField(Template)
    close_template: Template = ForeignKeyField(Template)
    # Acton
    # Notification: Group, Register, Local
    notification_group: NotificationGroup = ForeignKeyField(NotificationGroup)
    register_message = BooleanField(default=False)
    # TT System Action
    create_tt = BooleanField(default=False)
    tt_queue: str = StringField(required=False)
    # TT System that create escalation, Device by default
    tt_system: TTSystem | None = ReferenceField(TTSystem, required=False)
    # Repeat escalation
    repeat = BooleanField(default=False)
    # Subscribe
    # Assigned - User, From Contacts: Config, Local
    assigned_user: User | None = ForeignKeyField(User, required=False)
    ack_policy: str = StringField(
        choices=[
            ("D", "Disable"),
            ("U", "UnAck"),
            ("A", "Ack User"),
            ("S", "Ack Subscriber"),
        ],
        default="D",
    )
    # wait_ack = BooleanField(default=False)  # Wait alarm Acknowledge
    # wait_condition = BooleanField(default=False)
    # wait_approve = BooleanField(default=False) # Approved Escalation
    # Stop or continue to next rule
    stop_processing = BooleanField(default=False)

    def __str__(self) -> str:
        return f"{self.delay}: {self.create_tt}/{self.template}"

    @property
    def member(self) -> EscalationMember | None:
        if self.create_tt:
            return EscalationMember.TT_SYSTEM
        if self.notification_group:
            return EscalationMember.NOTIFICATION_GROUP
        return None

    def get_key(self, tt_system: str | None = None) -> str:
        if self.member == EscalationMember.TT_SYSTEM:
            tt_system = tt_system or (str(self.tt_system.id) if self.tt_system else None)
            # Unresolvable tt_system: return empty key (no-escalation miss)
            return tt_system or ""
        if self.member == EscalationMember.NOTIFICATION_GROUP:
            return str(self.notification_group.id)
        return ""

    def get_config(
        self,
        tt_login: str | None = None,
        pre_reason: str | None = None,
        promote_item: str | None = None,
    ) -> list[ActionConfig]:
        """"""
        r = []
        if self.notification_group:
            r.append(
                ActionConfig(
                    delay=self.delay,  # ty: ignore[invalid-argument-type]
                    action=AlarmAction.NOTIFY,
                    key=str(self.notification_group.id),
                    template=str(self.template.id) if self.template else None,
                    ack=self.alarm_ack if self.alarm_ack != "nack" else "unack",
                    min_severity=self.min_severity.severity if self.min_severity else None,
                    time_pattern=self.time_pattern.time_pattern if self.time_pattern else None,
                    allow_fail=True,
                )
            )
        if self.create_tt and self.tt_system:
            r.append(
                ActionConfig(
                    delay=self.delay,  # ty: ignore[invalid-argument-type]
                    action=AlarmAction.CREATE_TT,
                    key=str(self.tt_system.id),
                    template=str(self.template.id) if self.template else None,
                    ack=self.alarm_ack if self.alarm_ack != "nack" else "unack",
                    min_severity=self.min_severity.severity if self.min_severity else None,
                    time_pattern=self.time_pattern.time_pattern if self.time_pattern else None,
                    allow_fail=True,
                    pre_reason=pre_reason,
                    login=tt_login,
                    queue=self.tt_queue,
                    promote_item_policy=promote_item,
                    assigned=str(self.assigned_user.id) if self.assigned_user else None,
                )
            )
        if self.register_message:
            r.append(
                ActionConfig(
                    delay=self.delay,  # ty: ignore[invalid-argument-type]
                    action=AlarmAction.REGISTER_MESSAGE,
                    template=str(self.template.id) if self.template else None,
                    ack=self.alarm_ack if self.alarm_ack != "nack" else "unack",
                    min_severity=self.min_severity.severity if self.min_severity else None,
                    time_pattern=self.time_pattern.time_pattern if self.time_pattern else None,
                    allow_fail=True,
                )
            )
        if self.ack_policy == "U":
            r.append(
                ActionConfig(
                    delay=self.delay,  # ty: ignore[invalid-argument-type]
                    action=AlarmAction.UN_ACK,
                    template=str(self.template.id) if self.template else None,
                    ack=self.alarm_ack if self.alarm_ack != "nack" else "unack",
                    min_severity=self.min_severity.severity if self.min_severity else None,
                    time_pattern=self.time_pattern.time_pattern if self.time_pattern else None,
                    allow_fail=True,
                )
            )
        elif self.ack_policy == "A" and self.assigned_user:
            r.append(
                ActionConfig(
                    delay=self.delay,  # ty: ignore[invalid-argument-type]
                    action=AlarmAction.ACK,
                    key=str(self.assigned_user.id),
                    template=str(self.template.id) if self.template else None,
                    ack=self.alarm_ack if self.alarm_ack != "nack" else "unack",
                    min_severity=self.min_severity.severity if self.min_severity else None,
                    time_pattern=self.time_pattern.time_pattern if self.time_pattern else None,
                    allow_fail=True,
                )
            )
        return r
