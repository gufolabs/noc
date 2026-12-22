# ---------------------------------------------------------------------
# TTSystemItem
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    IntField,
    ReferenceField,
    StringField,
)

# NOC modules
from noc.models.ttsystem import TTSystem


class TTSystemItem(EmbeddedDocument):
    meta = {"strict": False}
    tt_system = ReferenceField(TTSystem)
    pre_reason = StringField()
    login = StringField()
    global_limit = IntField()
    max_escalation_retries = IntField(default=30)
