# ---------------------------------------------------------------------
# VLANItem
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from jinja2 import Template
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    ReferenceField,
    StringField,
)

from ..vlanfilter import VLANFilter
from ..vlanprofile import VLANProfile


class VLANItem(EmbeddedDocument):
    # vlan = IntField(required=True, min_value=1, max_value=4095)
    vlan = StringField(required=True)
    name = StringField()  # Autogenerate ?
    description = StringField()
    profile = ReferenceField(VLANProfile, required=False)

    def __str__(self) -> str:
        return f"{self.vlan}: {self.name}"

    def clean(self) -> None:
        # Validate vlan and name
        VLANFilter.compile(self.vlan)
        Template(self.name or "").render({"vlan": 1})
