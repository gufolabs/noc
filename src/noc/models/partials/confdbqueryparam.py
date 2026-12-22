# ----------------------------------------------------------------------
# ConfDBQueryParam
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import StringField

# NOC modules
from noc.models.types.confdbquery_consts import TYPE_MAP


class ConfDBQueryParam(EmbeddedDocument):
    meta = {"strict": False}
    name = StringField()
    type = StringField(choices=["str", "int", "bool", "ip"])
    default = StringField()
    description = StringField()

    def __str__(self):
        return self.name

    def to_json(self):
        return {
            "name": self.name,
            "type": self.type,
            "description": self.description,
            "default": self.default,
        }

    def get_parameter(self):
        return TYPE_MAP[self.type]
