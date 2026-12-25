# ---------------------------------------------------------------------
# Object notifications
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.model.base import NOCModel
from noc.core.model.mixins.by_id.model import ModelByIdMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin

from .administrativedomain import AdministrativeDomain
from .notificationgroup import NotificationGroup

OBJECT_TYPES = ["config", "dns", "prefix-list", "rpsl"]
OBJECT_TYPE_CHOICES = [(x, x) for x in OBJECT_TYPES if x != "config"]


class ObjectNotify(ModelIdMixin, ModelByIdMixin, NOCModel):
    """
    Attributes:
        type: Type
        notify_immediately: Notify Immediately
        notify_delayed: Notify Delayed
        administrative_domain: Administrative Domain
        notification_group: Notification Group
    """

    class Meta:
        app_label = "cm"
        db_table = "objectnotify"

    _model_id = "cm.ObjectNotify"

    type = models.CharField(max_length=16, choices=OBJECT_TYPE_CHOICES)
    administrative_domain: AdministrativeDomain | None = models.ForeignKey(
        AdministrativeDomain,
        blank=True,
        null=True,
        on_delete=models.CASCADE,
    )
    notify_immediately = models.BooleanField(default=False)
    notify_delayed = models.BooleanField(default=False)
    notification_group: NotificationGroup = models.ForeignKey(
        NotificationGroup, on_delete=models.CASCADE
    )

    def __str__(self) -> str:
        return f"({self.type}, {self.administrative_domain}, {self.notification_group})"
