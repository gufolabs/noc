# ----------------------------------------------------------------------
# CapsSettings
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    BooleanField,
    DynamicField,
    ReferenceField,
    StringField,
)

# NOC modules
from noc.core.caps.types import CapsConfig
from noc.models.capability import Capability
from noc.models.label import Label


class CapsSettings(EmbeddedDocument):
    meta = {"strict": False, "auto_create_index": False}

    # Required
    capability: Capability = ReferenceField(Capability, required=True)
    default_value = DynamicField()
    allow_manual = BooleanField(default=False)
    # Add to Reference
    ref_scope = StringField(required=False)
    # Wildcard
    set_label: Label | None = ReferenceField(Label, required=False)
    # ref_remote_system
    exposed = BooleanField(default=False)
    required = BooleanField(default=False)

    def __str__(self):
        return f"{self.capability.name}: D:{self.default_value}; M: {self.allow_manual}"

    def clean(self) -> None:
        super().clean()
        if self.default_value:
            self.capability.clean_value(self.default_value)
        if self.set_label:
            if not self.set_label.is_wildcard and not self.capability.type.is_logical:
                msg = "Only wildcard label may by set"
                raise ValueError(msg)
            if self.capability.type.is_logical and self.set_label.is_scoped:
                msg = "On boolean type only not-scoped Set"
                raise ValueError(msg)

    def get_config(self, exposed_models: list[str] | None = None) -> CapsConfig:
        """"""
        return CapsConfig(
            default_value=self.default_value or None,
            allow_manual=self.allow_manual,
            ref_scope=self.ref_scope,
            set_label=self.set_label.name if self.set_label else None,
            required=self.required,
            expose_models=exposed_models if self.exposed else None,
        )
