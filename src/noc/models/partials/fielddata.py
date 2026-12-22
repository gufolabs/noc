# ---------------------------------------------------------------------
# FieldData
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    ReferenceField,
    StringField,
)

# NOC modules
from noc.models.capability import Capability
from noc.models.label import Label


class FieldData(EmbeddedDocument):
    meta = {"strict": False, "auto_create_index": False}

    field = StringField(required=False)
    capability: Capability | None = ReferenceField(Capability)
    wildcard = ReferenceField(Label, required=False)
    # operations: List[str] = ListField(StringField(
    #     choices=["create", "update", "delete", "topology", "any"], default="any"),
    # )
    condition = StringField(
        choices=[
            "regex",
            "contains",
            "exists",
            "eq",
            "ne",
            "gte",
            "gt",
            "lte",
            "lt",
            "any",
            # Len (for), exists, not_one, add_ctx
        ],
        default="any",
    )
    value = StringField(required=False)
    # Action Context
    set_context = StringField(required=False)

    def __str__(self):
        field = self.field or self.capability
        if self.condition and self.value:
            r = f"{field} {self.condition} {self.value}"
        else:
            r = field
        if self.set_context:
            r = f"{r} (set: {self.set_context})"
        return r

    def clean(self) -> None:
        super().clean()
        if not self.field and not self.capability:
            msg = "Field or Caps Must Be set"
            raise ValueError(msg)

    def get_match_expr(self) -> dict[str, Any]:
        """"""
        if self.capability:
            return {"caps": {"$in": [self.capability.name]}}
        # Field matcher
        if self.condition and self.value:
            return {self.field: {f"${self.condition}": self.value}}
        return {}

    @property
    def json_data(self) -> dict[str, Any]:
        r = {"field": self.field}
        if self.capability:
            r["capability__uuid"] = str(self.capability.uuid)
        if self.condition and self.value:
            r |= {"condition": self.condition, "value": self.value}
        if self.set_context:
            r["set_context"] = self.set_context
        return r
