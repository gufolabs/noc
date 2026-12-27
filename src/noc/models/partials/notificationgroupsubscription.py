# ---------------------------------------------------------------------
# NotificationGroupSubscription
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# Third-party modules
from django.contrib.postgres.fields import ArrayField
from django.db.models import CASCADE, CharField, ForeignKey

# NOC modules
from noc.core.model.base import NOCModel
from noc.core.model.fields import DocumentReferenceField
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.mx import MessageMeta, NotificationContact

from .. import get_model
from ..notificationgroup import NotificationGroup
from ..remotesystem import RemoteSystem


class NotificationGroupSubscription(ModelIdMixin, NOCModel):
    """
    Attributes:
        notification_group: Notification Group
    """

    class Meta:
        app_label = "main"
        db_table = "notificationgroupsubscription"
        unique_together = [("notification_group_id", "model_id", "instance_id", "remote_system")]

    _model_id = "main.NotificationGroupSubscription"

    notification_group: NotificationGroup = ForeignKey(NotificationGroup, on_delete=CASCADE)
    # On Group
    model_id = CharField(max_length=50)
    instance_id = CharField(max_length=100)
    watchers: list[str] = ArrayField(CharField(max_length=100), blank=True, null=True)
    suppresses: list[str] = ArrayField(CharField(max_length=100), blank=True, null=True)
    remote_system = DocumentReferenceField(RemoteSystem, null=True, blank=True)

    def is_match(self, meta: dict[MessageMeta, Any]) -> bool:
        # time_pattern
        if f"m:{self.model_id}:{self.instance_id}" == meta[MessageMeta.WATCH_FOR]:
            return False
        if not self.watchers:
            return True
        if self.watchers and MessageMeta.FROM not in meta:
            return False
        return meta[MessageMeta.FROM] in self.watchers

    @property
    def contacts(self) -> list[NotificationContact]:
        contacts = []
        for w in self.get_watchers(exclude_suppressed=True):
            contacts += w.contacts
        return contacts

    def get_watchers(self, exclude_suppressed: bool = False):
        r = []
        for w in self.watchers:
            if exclude_suppressed and self.suppresses and w in self.suppresses:
                continue
            mid, oid = w.split(":")
            model = get_model(mid)
            w = model.get_by_id(oid)  # ty: ignore[missing-union-attribute]
            if w:
                r.append(w)
        return r
