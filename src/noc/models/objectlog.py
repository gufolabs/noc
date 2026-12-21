# ---------------------------------------------------------------------
# ObjectLog model
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from mongoengine.document import Document
from mongoengine.fields import DateTimeField, ObjectIdField, StringField

# NOC modules
from noc.core.model.mixins.model_id.base import ModelIdMixin


class ObjectLog(ModelIdMixin, Document):
    meta = {
        "collection": "objectlog",
        "strict": False,
        "auto_create_index": False,
        "indexes": ["object"],
    }
    _model_id = "inv.ObjectLog"

    # Inventory object reference
    object = ObjectIdField()
    # Timestamp
    ts = DateTimeField()
    # Username
    user = StringField()
    # NOC subsystem
    system = StringField()
    # Managed object name
    managed_object = StringField()
    # Operation
    # * CREATE - Object created
    # * CHANGE - Object changed
    # * CONNECT - Object connected
    # * DISCONNECT - Object disconnected
    # * INSERT - Object moved into container
    # * REMOVE - Object removed from container
    # * PARAM_CHANGED - Object param changed
    # * PARAM_RESET - Object param deleted
    op = StringField()
    # Message
    message = StringField()
