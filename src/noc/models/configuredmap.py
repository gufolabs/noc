# ---------------------------------------------------------------------
# Configured Map
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Future imports

# Third-party modules
from mongoengine.document import Document
from mongoengine.fields import (
    BooleanField,
    EmbeddedDocumentListField,
    IntField,
    ReferenceField,
    StringField,
)

# NOC modules
from noc.core.model.mixins.by_id.document import DocumentByIdMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.topology.types import Layout

from .imagestore import ImageStore
from .partials.alarmfilter import AlarmFilter  # noqa: F401
from .partials.linkitem import LinkItem  # noqa: F401
from .partials.nodeitem import NodeItem  # noqa: F401
from .partials.objectfilter import ObjectFilter  # noqa: F401

# drawtype
# color


class ConfiguredMap(ModelIdMixin, DocumentByIdMixin, Document):
    """
    Customer MAC address database
    """

    meta = {
        "collection": "configuredmaps",
        "strict": False,
        "auto_create_index": False,
        "indexes": ["name"],
    }
    _model_id = "inv.ConfiguredMap"

    name = StringField()
    #
    # layout = StringField(choices=["auto", "manual", "spring", "radial"], default="manual")
    layout = StringField(
        choices=[(x.value, x.name) for x in Layout],
        default="M",
    )
    # Map size
    width = IntField(min_value=0)
    height = IntField(min_value=0)
    background_image = ReferenceField(ImageStore)
    background_opacity = IntField(min_value=0, max_value=100, default=30)
    # Global status filter, may be changed by MapSettings
    status_filter = EmbeddedDocumentListField(AlarmFilter)
    # Add linked Node to map
    add_linked_node = BooleanField(default=True)
    # Add founded system links to map
    add_topology_links = BooleanField(default=False)
    # Add portals to external nodes
    enable_node_portal = BooleanField(default=True)
    nodes = EmbeddedDocumentListField(NodeItem)
    links = EmbeddedDocumentListField(LinkItem)
    # lines

    def __str__(self) -> str:
        return str(self.name)

    def get_node_by_id(self, nid) -> NodeItem | None:
        for n in self.nodes:
            if n.id == nid:
                return n
        return None
