# ----------------------------------------------------------------------
# RouteTargetItem
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import StringField

# NOC modules
from noc.core.mongo.fields import ForeignKeyField

from ..managedobject import ManagedObject


class RouteTargetItem(EmbeddedDocument):
    """
    Global (managed_object is None) or object-local VRF topology settings
    """

    rd = StringField()
    managed_object = ForeignKeyField(ManagedObject)
    # forwarding_instance
    op = StringField(choices=[("both", "both"), ("import", "import"), ("export", "export")])  # ty: ignore[invalid-argument-type]
    target = StringField()
