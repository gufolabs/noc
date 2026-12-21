# ---------------------------------------------------------------------
# Covered Objects
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from mongoengine.document import Document
from mongoengine.fields import IntField

# NOC modules
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.mongo.fields import PlainReferenceField
from noc.inv.models.object import Object

from .coverage import Coverage


class CoveredObject(ModelIdMixin, Document):
    meta = {
        "collection": "coveredobjects",
        "strict": False,
        "auto_create_index": False,
        "indexes": ["coverage", "object"],
    }
    _model_id = "inv.CoveredObject"
    coverage = PlainReferenceField(Coverage)
    # Coverage preference.
    # The more is the better
    # Zero means coverage is explicitly disabled for ordering
    preference = IntField(default=100)

    object = PlainReferenceField(Object)

    def __str__(self):
        return f"{self.coverage.name} {self.object.name or self.object.id}"
