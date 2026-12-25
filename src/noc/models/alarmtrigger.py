# ---------------------------------------------------------------------
# AlarmTrigger
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.model.base import NOCModel
from noc.core.model.fields import DocumentReferenceField
from noc.core.model.mixins.by_id.model import ModelByIdMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin

from .notificationgroup import NotificationGroup
from .resourcegroup import ResourceGroup
from .template import Template
from .timepattern import TimePattern


class AlarmTrigger(ModelIdMixin, ModelByIdMixin, NOCModel):
    """
    Attributes:
        name: Name
        is_enabled: Is Enabled
        description: Description
        alarm_class_re: Alarm class RE
        condition: Condition
        handler: Handler
        time_pattern: Time Pattern
        notification_group: Notification Group
        template: Template
    """

    class Meta:
        db_table = "alarmtrigger"
        app_label = "fm"

    _model_id = "fm.AlarmTrigger"

    name = models.CharField(max_length=64, unique=True)
    is_enabled = models.BooleanField(default=True)
    description = models.CharField(max_length=256, null=True, blank=True)
    alarm_class_re = models.CharField(max_length=256)
    condition = models.CharField(max_length=256, default="True")
    time_pattern: TimePattern | None = models.ForeignKey(
        TimePattern, null=True, blank=True, on_delete=models.CASCADE
    )
    resource_group: ResourceGroup | None = DocumentReferenceField(
        ResourceGroup, null=True, blank=True
    )
    notification_group: NotificationGroup | None = models.ForeignKey(
        NotificationGroup,
        null=True,
        blank=True,
        on_delete=models.CASCADE,
    )
    template: Template | None = models.ForeignKey(
        Template, null=True, blank=True, on_delete=models.CASCADE
    )
    handler = models.CharField(max_length=128, null=True, blank=True)

    def __str__(self) -> str:
        return f"{self.alarm_class_re} <<<{self.condition}>>>"
