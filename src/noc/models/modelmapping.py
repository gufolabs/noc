# ---------------------------------------------------------------------
# ModelMapping model
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from mongoengine.document import Document
from mongoengine.fields import BooleanField, StringField

# NOC modules
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.mongo.fields import PlainReferenceField

from .objectmodel import ObjectModel


class ModelMapping(ModelIdMixin, Document):
    meta = {"collection": "modelmappings", "strict": False, "auto_create_index": False}
    _model_id = "inv.ModelMapping"

    # Vendor, as returned by get_inventory
    vendor = StringField()
    # Part number, as returned by get_inventory
    part_no = StringField()
    # Serial number ranges, if applicable
    from_serial = StringField()
    to_serial = StringField()
    model: ObjectModel = PlainReferenceField(ObjectModel, required=True)
    is_active = BooleanField(default=True)
    description = StringField(required=False)
