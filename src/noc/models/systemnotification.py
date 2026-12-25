# ----------------------------------------------------------------------
# SystemNotification
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.model.base import NOCModel
from noc.core.model.mixins.by_id.model import ModelByIdMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin

from .notificationgroup import NotificationGroup


class SystemNotification(ModelIdMixin, ModelByIdMixin, NOCModel):
    """
    System Notifications

    Attributes:
        name: Name
        notification_group: Notification Group
    """

    class Meta:
        app_label = "main"
        db_table = "systemnotification"

    _model_id = "main.SystemNotification"

    name = models.CharField(max_length=64, unique=True)
    notification_group: NotificationGroup | None = models.ForeignKey(
        NotificationGroup,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
    )

    def __str__(self) -> str:
        return str(self.name)

    @classmethod
    def get_notification_group(cls, name):
        try:
            sn = SystemNotification.objects.get(name=name)
            return sn.notification_group
        except SystemNotification.DoesNotExist:  # Ignore undefined notifications
            return None

    @classmethod
    def notify(cls, name, subject, body, link=None) -> None:
        n = cls.get_notification_group(name)
        if n:
            n.notify(subject=subject, body=body, link=link)
