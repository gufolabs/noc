# ---------------------------------------------------------------------
# Action
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    ReferenceField,
    StringField,
)

# NOC modules
from noc.core.fm.enum import AlarmAction
from noc.core.fm.request import ActionConfig
from noc.core.mongo.fields import ForeignKeyField, PlainReferenceField
from noc.models.action import Action as ObjectAction
from noc.models.handler import Handler
from noc.models.notificationgroup import NotificationGroup
from noc.models.template import Template
from noc.models.user import User


class Action(EmbeddedDocument):
    meta = {"strict": False, "auto_create_index": False}

    when = StringField(
        default="raise",
        choices=[
            ("update", "When Alarm Update"),  # Update
            ("raise", "When raise alarm"),
            ("clear", "When clear alarm"),
        ],
    )
    handler: Handler | None = PlainReferenceField(Handler, required=False)
    notification_group = ForeignKeyField(NotificationGroup, required=False)
    user: User | None = ForeignKeyField(User, required=False)
    template: Template | None = ForeignKeyField(Template, required=False)
    message: str = StringField(required=False)
    object_action: ObjectAction | None = ReferenceField(ObjectAction)
    # Run Diagnostic
    # script
    # allow_fail: bool = BooleanField(default=True) To check
    # manually: bool = BooleanField(default=True)
    # Sync collection Default ?

    def __str__(self):
        r = []
        if self.handler:
            r.append(f"H::{self.handler}")
        if self.notification_group:
            r.append(f"NG::{self.notification_group}")
        if self.user:
            r.append(f"U::{self.user.username}")
        if self.object_action:
            r.append(f"OA::{self.object_action}")
        return f"{self.when}: {';'.join(r)}"

    def get_config(self) -> list[ActionConfig]:
        """Get AlarmAction Config"""
        r = []
        when = {"raise": "on_start", "clear": "on_end", "update": "any"}[self.when]
        if self.handler:
            r.append(
                ActionConfig(
                    when=when,
                    action=AlarmAction.HANDLER,
                    key=str(self.handler.handler),
                    template=str(self.template.id) if self.template else None,
                    subject=self.message,
                )
            )
        if self.notification_group:
            r.append(
                ActionConfig(
                    when=when,
                    action=AlarmAction.NOTIFY,
                    key=str(self.notification_group.id),
                    template=str(self.template.id) if self.template else None,
                    subject=self.message,
                )
            )
        if self.user:
            r.append(
                ActionConfig(
                    when=when,
                    action=AlarmAction.ACK,
                    key=str(self.user.id),
                    template=str(self.template.id) if self.template else None,
                    subject=self.message,
                )
            )
        return r
