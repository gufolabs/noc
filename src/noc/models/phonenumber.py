# ---------------------------------------------------------------------
# PhoneRange model
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Future imports
from __future__ import annotations

# Third-party modules
from mongoengine.document import Document
from mongoengine.errors import ValidationError
from mongoengine.fields import DateTimeField, ListField, ObjectIdField, StringField

# NOC modules
from noc.core.model.mixins.by_id.document import DocumentByIdMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.mongo.fields import ForeignKeyField, PlainReferenceField
from noc.core.resourcegroup.decorator import resourcegroup
from noc.core.text import clean_number
from noc.core.wf.decorator import workflow

from .administrativedomain import AdministrativeDomain
from .dialplan import DialPlan
from .numbercategory import NumberCategory
from .phonenumberprofile import PhoneNumberProfile
from .phonerange import PhoneRange
from .project import Project
from .service import Service
from .state import State


@resourcegroup
@workflow
class PhoneNumber(ModelIdMixin, DocumentByIdMixin, Document):
    meta = {
        "collection": "phonenumbers",
        "strict": False,
        "auto_create_index": False,
        "indexes": [
            "static_service_groups",
            "effective_service_groups",
            "static_client_groups",
            "effective_client_groups",
        ],
    }
    _model_id = "phone.PhoneNumber"

    number = StringField()
    profile: PhoneNumberProfile = PlainReferenceField(PhoneNumberProfile, required=True)
    state: State | None = PlainReferenceField(State)
    dialplan: DialPlan = PlainReferenceField(DialPlan, required=True)
    phone_range: PhoneRange | None = PlainReferenceField(PhoneRange)
    category: NumberCategory | None = PlainReferenceField(NumberCategory)
    description = StringField()
    service: Service | None = PlainReferenceField(Service)
    project: Project | None = ForeignKeyField(Project)
    protocol = StringField(
        default="SIP",
        choices=[
            ("SIP", "SIP"),
            ("H323", "H.323"),
            ("SS7", "SS7"),
            ("MGCP", "MGCP"),
            ("H247", "H.247"),
            ("ISDN", "ISDN"),
            ("Skinny", "Skinny"),
        ],
    )
    # Auto-change status to F after *allocated_till*
    allocated_till = DateTimeField()
    # Last state change
    changed = DateTimeField()
    administrative_domain: AdministrativeDomain | None = ForeignKeyField(AdministrativeDomain)
    # Resource groups
    static_service_groups = ListField(ObjectIdField())
    effective_service_groups = ListField(ObjectIdField())
    static_client_groups = ListField(ObjectIdField())
    effective_client_groups = ListField(ObjectIdField())

    def __str__(self) -> str:
        return str(self.number)

    def clean(self) -> None:
        super().clean()
        # Check number is valid integer
        self.number = clean_number(self.number or "")
        if not self.number:
            msg = "Empty phone number"
            raise ValidationError(msg)
        # Change parent
        self.phone_range = PhoneRange.get_closest_range(
            dialplan=self.dialplan, from_number=self.number
        )
        # Set profile when necessary
        if not self.profile:
            if not self.phone_range:
                msg = "Either range or profile must be set"
                raise ValidationError(msg)
            profile = self.phone_range.profile
            if not profile:
                msg = "Phone range has no profile"
                raise ValidationError(msg)
            self.profile = profile.default_number_profile

    @property
    def enum(self) -> str:
        return ".".join(reversed(self.number)) + ".e164.arpa"

    def get_css_class(self) -> str | None:
        return self.profile.get_css_class() if self.profile else None
