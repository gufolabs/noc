# ---------------------------------------------------------------------
# NumberCategoryRule
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import BooleanField, StringField

# NOC modules
from noc.core.mongo.fields import PlainReferenceField
from noc.models.dialplan import DialPlan


class NumberCategoryRule(EmbeddedDocument):
    dialplan = PlainReferenceField(DialPlan)
    mask = StringField()
    is_active = BooleanField()
    description = StringField()
