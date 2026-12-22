# ----------------------------------------------------------------------
# CapsItem
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from typing import Any

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import DynamicField, StringField

# NOC modules
from noc.core.mongo.fields import PlainReferenceField
from noc.models.capability import Capability


class CapsItem(EmbeddedDocument):
    capability: Capability = PlainReferenceField(Capability)
    value = DynamicField()
    # Source name like "caps", "interface", "manual"
    source = StringField()
    scope = StringField()

    def __str__(self):
        if self.scope:
            return f"{self.capability.name}@{self.scope} = {self.value}"
        return f"{self.capability.name} = {self.value}"

    @classmethod
    def get_caps(cls, *args: list[CapsItem], scope: str | None = None) -> dict[str, Any]:
        """
        Consolidate capabilities list and return resulting dict of
        caps name -> caps value. First appearance of capability
        overrides later ones.
        Args:
            scope: Scope Name
        """
        r: dict[str, Any] = {}
        for caps in args:
            for ci in caps:
                cn = ci.capability.name
                if cn in r and (not scope or ci.scope != scope):
                    continue
                r[cn] = ci.value
        return r

    def clean(self) -> None:
        if self.capability:
            self.value = self.capability.clean_value(self.value)
