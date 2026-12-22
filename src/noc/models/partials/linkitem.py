# ---------------------------------------------------------------------
# LinkItem
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    IntField,
    ListField,
    ObjectIdField,
    ReferenceField,
    StringField,
)

# NOC modules
from noc.models.link import Link


class LinkItem(EmbeddedDocument):
    meta = {"strict": False, "auto_create_index": False}
    type = StringField(choices=["p2p", "cloud", "aggregate"], default="p2p")
    link = ReferenceField(Link)
    source_node = ObjectIdField()  # node_id
    target_nodes = ListField(ObjectIdField())  # node_id
    color = IntField()
    drawtype = StringField(choices=["solid", "bold", "dotted", "dashed"])
