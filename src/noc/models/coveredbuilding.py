# ---------------------------------------------------------------------
# Covered Buildings
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from mongoengine.document import Document
from mongoengine.fields import IntField, StringField

# NOC modules
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.mongo.fields import PlainReferenceField

from .building import Building
from .coverage import Coverage


class CoveredBuilding(ModelIdMixin, Document):
    meta = {
        "collection": "coveredbuildings",
        "strict": False,
        "auto_create_index": False,
        "indexes": ["building", "coverage"],
    }
    _model_id = "inv.CoveredBuilding"
    coverage: Coverage | None = PlainReferenceField(Coverage)
    # Coverage preference.
    # The more is the better
    # Zero means coverage is explicitly disabled for ordering
    preference = IntField(default=100)

    building: Building | None = PlainReferenceField(Building)
    entrance = StringField(required=False)
    # Covered homes
    homes = IntField()

    def __str__(self) -> str:
        coverage_name = self.coverage.name if self.coverage else ""
        building = self.building
        address = (
            building.primary_address.display_ru() if building and building.primary_address else ""
        )
        return f"{coverage_name} {address}"
