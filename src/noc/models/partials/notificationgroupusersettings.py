# ---------------------------------------------------------------------
# NotificationGroupUserSettings
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import datetime as dt

# Third-party modules
from django.db.models import CASCADE, BooleanField, CharField, DateTimeField, ForeignKey

# NOC modules
from noc.core.model.base import NOCModel
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.mx import NotificationContact
from noc.models.notificationgroup import USER_NOTIFICATION_METHOD_CHOICES, NotificationGroup
from noc.models.timepattern import TimePattern
from noc.models.user import User


class NotificationGroupUserSettings(ModelIdMixin, NOCModel):
    """
    Attributes:
        method: Method
        expired_at: Expired Subscription After
        suppress: Deactivate Subscription
        notification_group: Notification Group
        time_pattern: Time Pattern
        user: User
    """

    class Meta:
        app_label = "main"
        db_table = "main_notificationgroupusersettings"
        unique_together = [("notification_group_id", "user_id")]

    _model_id = "main.NotificationGroupUserSettings"

    notification_group: NotificationGroup = ForeignKey(NotificationGroup, on_delete=CASCADE)
    time_pattern: TimePattern | None = ForeignKey(
        TimePattern, on_delete=CASCADE, null=True, blank=True
    )
    user: User = ForeignKey(User, on_delete=CASCADE)
    method = CharField(max_length=16, choices=USER_NOTIFICATION_METHOD_CHOICES)
    policy = CharField(
        max_length=1,
        choices=[
            ("D", "Disable"),  # Direct
            ("A", "Any"),
            ("W", "Only Watch"),
            ("F", "Favorites Only"),
        ],
        default="A",
        null=False,
        blank=False,
    )
    title_tag: str = CharField(max_length=30, blank=True)
    expired_at: dt.datetime | None = DateTimeField(auto_now_add=False)
    suppress = BooleanField(default=False)

    def __str__(self):
        return f"{self.user.username}@{self.notification_group.name}: {self.time_pattern.name if self.time_pattern else ''}"

    @property
    def contacts(self) -> list[NotificationContact]:
        contacts = []
        for c in self.user.contacts:
            if self.method and c.method != self.method:
                continue
            if self.title_tag:
                contacts.append(
                    NotificationContact(
                        contact=c.contact,
                        method=c.method,
                        language=c.language,
                        time_pattern=c.time_pattern,
                        title_tag=self.title_tag,
                    )
                )
            else:
                contacts.append(c)
        return contacts
