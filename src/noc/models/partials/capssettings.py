# ----------------------------------------------------------------------
# CapsSettings
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import BooleanField, DynamicField, StringField

# NOC modules
from noc.core.caps.types import CapsConfig
from noc.core.mongo.fields import PlainReferenceField
from noc.models.capability import Capability


class CapsSettings(EmbeddedDocument):
    meta = {"strict": False, "auto_create_index": False}

    # Required
    capability: Capability = PlainReferenceField(Capability, required=True)
    default_value = DynamicField()
    allow_manual = BooleanField(default=False)
    ref_scope = StringField(required=False)
    # ref_remote_system

    def __str__(self):
        return f"{self.capability.name}: D:{self.default_value}; M: {self.allow_manual}"

    def clean(self) -> None:
        super().clean()
        if self.default_value:
            self.capability.clean_value(self.default_value)

    def get_config(self) -> CapsConfig:
        """"""
        return CapsConfig(
            default_value=self.default_value or None,
            allow_manual=self.allow_manual,
            ref_scope=self.ref_scope,
        )
