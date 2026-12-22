# ---------------------------------------------------------------------
# NodeItem
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
import bson
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    BooleanField,
    EmbeddedDocumentField,
    EmbeddedDocumentListField,
    IntField,
    ObjectIdField,
    StringField,
)

# NOC modules
from noc.core.mongo.fields import PlainReferenceField
from noc.core.topology.base import loader as topo_loader
from noc.core.topology.types import Portal, TopologyNode
from noc.models.cpe import CPE
from noc.models.glyph import Glyph
from noc.models.managedobject import ManagedObject
from noc.models.networksegment import NetworkSegment
from noc.models.object import Object
from noc.models.partials.alarmfilter import AlarmFilter
from noc.models.partials.objectfilter import ObjectFilter
from noc.models.resourcegroup import ResourceGroup


class NodeItem(EmbeddedDocument):
    meta = {"strict": False, "auto_create_index": False}
    node_id = ObjectIdField(default=bson.ObjectId)
    parent = ObjectIdField()
    # Generator Config
    node_type = StringField(
        choices=["objectgroup", "managedobject", "objectsegment", "cpe", "container", "other"]
    )
    object_filter: ObjectFilter = EmbeddedDocumentField(ObjectFilter)
    add_nested = BooleanField()  # Add nested nodes (if supported) all nodes from group or children
    # Draw block
    glyph = PlainReferenceField(Glyph)
    # Title
    title = StringField()
    title_position = StringField()
    # Size
    width = IntField()
    height = IntField()
    # default options
    collapsed = BooleanField()
    status_filter = EmbeddedDocumentListField(AlarmFilter)
    # Link to other map
    portal_generator = StringField()
    portal_id = StringField()
    map_portal = ObjectIdField()

    NODE_TYPE_MODEL = {
        "managedobject": ManagedObject,
        "objectgroup": ResourceGroup,
        "objectsegment": NetworkSegment,
        "container": Object,
        "cpe": CPE,
    }

    def __str__(self):
        return f"{self.node_type}:{self.object_filter}"

    def __hash__(self):
        return hash(self.node_id)

    @property
    def id(self):
        if self.node_type == "managedobject":
            return str(self.object.id)
        return str(self.node_id)

    @property
    def object(self):
        if self.node_type == "other":
            return None
        if self.node_type == "managedobject" and self.object_filter.managed_object:
            return self.object_filter.managed_object
        if self.node_type == "objectgroup" and self.object_filter.resource_group:
            return self.object_filter.resource_group
        if self.node_type == "objectsegment" and self.object_filter.segment:
            return self.object_filter.segment
        if self.node_type == "cpe" and self.object_filter.cpe:
            return self.object_filter.cpe
        if self.node_type == "container" and self.object_filter.container:
            return self.object_filter.container
        return None

    @property
    def portal(self) -> Portal | None:
        if self.map_portal:
            return Portal(generator="configured", id=str(self.map_portal))
        if self.node_type == "objectgroup":
            return Portal(generator="objectgroup", id=str(self.object_filter.resource_group.id))
        if self.node_type == "objectsegment":
            return Portal(generator="segment", id=str(self.object_filter.segment.id))
        if self.node_type == "container":
            return Portal(generator="container", id=str(self.object_filter.container.id))
        if self.node_type == "other" and self.portal_generator:
            return Portal(
                generator=self.portal_generator,
                id=self.portal_id,
                settings=self.get_generator_settings(),
            )
        return None

    def get_topology_node(self) -> TopologyNode:
        if self.object:
            n: TopologyNode = self.object.get_topology_node()
        else:
            n = TopologyNode(
                id=str(self.id),
                title=self.title or "",
                type=self.node_type,
            )
        if self.stencil:
            n.stencil = self.stencil
        if self.title:
            n.title = self.title
        if self.parent:
            n.parent = str(self.parent)
        if self.object_filter:
            n.object_filter = self.get_generator_settings()
        return n

    def get_generator_settings(self) -> dict[str, str] | None:
        r = {}
        if not self.object_filter:
            return r
        if self.object_filter.segment:
            r["segment"] = str(self.object_filter.segment.id)
        if self.object_filter.resource_group:
            r["resource_group"] = str(self.object_filter.resource_group.id)
        if self.object_filter.container:
            r["container"] = str(self.object_filter.container.id)
        return r

    def clean(self) -> None:
        # NOC modules
        from noc.models.mapsettings import MapSettings

        if self.map_portal:
            self.portal_id = str(self.map_portal)
        elif self.portal_generator and not self.portal_id:
            # New settings
            gen = topo_loader[self.portal_generator](**self.get_generator_settings())
            self.portal_id = str(gen.gen_id)
        settings = MapSettings.ensure_settings(
            self.portal_generator, str(self.portal_id), **self.get_generator_settings()
        )
        # if settings.gen_hints != self.get_generator_settings():
        # changed settings
        settings.save()
