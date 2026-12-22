# ----------------------------------------------------------------------
# VLANFilterItem
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    StringField,
)

# NOC modules
from noc.core.mongo.fields import PlainReferenceField
from noc.models.types.label_consts import VLANFILTER_LABEL_SCOPES
from noc.models.vlanfilter import VLANFilter


class VLANFilterItem(EmbeddedDocument):
    vlan_filter = PlainReferenceField(VLANFilter, required=True)
    condition = StringField(choices=["all", "any"])
    scope = StringField(choices=list(VLANFILTER_LABEL_SCOPES), required=True)
