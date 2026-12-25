# ---------------------------------------------------------------------
# CollectorMappingItem
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    BooleanField,
    ListField,
    StringField,
)

# NOC modules
from noc.core.mongo.fields import PlainReferenceField

from ..measurementunits import MeasurementUnits


class CollectorMappingItem(EmbeddedDocument):
    meta = {"strict": False}

    sender = StringField(choices=["zabbix", "noc_agent", "any"], default="any")
    collector = StringField()
    field = StringField()
    aliases = ListField(StringField())
    allow_partial_match = BooleanField(default=False)
    in_labels = ListField(StringField())
    unit = PlainReferenceField(MeasurementUnits)

    def __str__(self) -> str:
        return f"{self.collector}.{self.field}"

    def json_data(self) -> dict[str, Any]:
        r = {
            "sender": self.sender,
            "collector": self.collector,
            "field": self.field,
            "allow_partial_match": self.allow_partial_match,
        }
        if self.aliases:
            r["aliases"] = list(self.aliases)
        if self.in_labels:
            r["in_labels"] = list(self.in_labels)
        if self.unit:
            r["unit__code"] = self.unit.code
        return r

    def get_config(self) -> dict[str, Any]:
        return {
            "sender": self.sender,
            "collector": self.collector,
            "field": self.field,
            "allow_partial_match": self.allow_partial_match,
            "aliases": list(self.aliases or []),
            "labels": list(self.in_labels or []),
            "unit": self.unit.code if self.unit else None,
        }
