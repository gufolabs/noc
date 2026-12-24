# ----------------------------------------------------------------------
# <describe module here>
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-part modules
# Third-party modules
from mongoengine.document import Document
from mongoengine.fields import BooleanField, GeoPointField, IntField, StringField

# NOC modules
from noc.core.model.mixins.model_id.base import ModelIdMixin


class Area(ModelIdMixin, Document):
    meta = {"strict": False, "auto_create_index": False, "collection": "areas"}
    _model_id = "gis.Area"

    name = StringField()
    is_active = BooleanField(default=True)
    min_zoom = IntField(default=0)
    max_zoom = IntField(default=18)
    # (EPSG:4326) coordinates
    SW = GeoPointField()
    NE = GeoPointField()
    description = StringField(required=False)

    def __str__(self) -> str:
        return str(self.name)
