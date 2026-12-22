# ---------------------------------------------------------------------
# VLANTranslation
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    ReferenceField,
    StringField,
)

# NOC modules
from noc.models.vlan import VLAN
from noc.models.vlanfilter import VLANFilter


class VLANTranslation(EmbeddedDocument):
    filter = ReferenceField(VLANFilter)
    rule = StringField(
        choices=[
            # Rewrite tag to parent vlan's
            ("map", "map"),
            # Append parent tag as S-VLAN
            ("push", "push"),
        ],
        default="push",
    )
    parent_vlan = ReferenceField(VLAN)
