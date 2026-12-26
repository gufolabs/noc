# ---------------------------------------------------------------------
# PhoneRangeProfile model
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Future imports
from __future__ import annotations

# Third-party modules
from mongoengine.document import Document
from mongoengine.fields import IntField, StringField

# NOC modules
from noc.core.model.decorator import on_delete_check
from noc.core.model.mixins.by_id.document import DocumentByIdMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.mongo.fields import ForeignKeyField, PlainReferenceField

from .phonenumberprofile import PhoneNumberProfile
from .style import Style
from .workflow import Workflow


@on_delete_check(check=[("phone.PhoneRange", "profile")])
class PhoneRangeProfile(ModelIdMixin, DocumentByIdMixin, Document):
    meta = {"collection": "phonerangeprofiles", "strict": False, "auto_create_index": False}
    _model_id = "phone.PhoneRangeProfile"

    name = StringField(unique=True, required=True)
    description = StringField()
    # Default phone number profile
    default_number_profile: PhoneNumberProfile = PlainReferenceField(
        PhoneNumberProfile, required=True
    )
    # Cooldown time in days
    # Time when number will be automatically transferred from C to F state
    cooldown = IntField(default=30)
    style: Style | None = ForeignKeyField(Style)
    workflow: Workflow = PlainReferenceField(Workflow, required=True)

    def __str__(self) -> str:
        return self.name

    def get_css_class(self) -> str | None:
        return self.style.get_css_class() if self.style else None
