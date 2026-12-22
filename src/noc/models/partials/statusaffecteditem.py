# ----------------------------------------------------------------------
# StatusAffectedItem
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from typing import Self

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    BooleanField,
    EnumField,
    IntField,
    StringField,
)

# NOC modules
from noc.models.types.servicestatus import AffectedItem, Status


class StatusAffectedItem(EmbeddedDocument):
    """
    Factors affected to service oper status
    Attributes:
        * id: Factors instance id
        * reason: Text reason that factors applied
        * service_status: Set oper status/ for service factors
        * label: Optional factor description
        * weight: Factors weight
        * inactive: Factors not affected
        * source: Factor source
    """

    meta = {"strict": False, "auto_create_index": False}

    id = StringField(required=True)
    service_status: Status = EnumField(Status, default=Status.UNKNOWN)
    reason = StringField(required=True)
    label = StringField(required=False)
    weight = IntField(default=1)
    inactive = BooleanField(default=False)
    source = StringField(required=True, default="other")

    def __str__(self) -> str:
        if self.inactive:
            return f"{self.source} ({self.service_status}) INACTIVE"
        return f"{self.source} ({self.service_status})"

    @property
    def item(self) -> AffectedItem:
        """Return Affected"""
        return AffectedItem(
            id=self.id,
            reason=self.reason,
            service_status=self.service_status,
            label=self.label or "",
            weight=self.weight,
            source=self.source,
        )

    @classmethod
    def from_item(cls: type[Self], data: AffectedItem) -> Self:
        """Build item from data"""
        return cls(
            id=str(data.id),
            service_status=data.service_status,
            reason=data.reason,
            label=data.label,
            weight=data.weight,
            source=data.source,
        )
