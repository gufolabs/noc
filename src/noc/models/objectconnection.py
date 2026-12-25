# ---------------------------------------------------------------------
# ObjectConnection model
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Future imports

# Python modules
from collections.abc import Iterator
from typing import Any

# Third-party modules
import geojson
from mongoengine.document import Document
from mongoengine.fields import (
    DictField,
    EmbeddedDocumentListField,
    LineStringField,
    ReferenceField,
    StringField,
)

# NOC modules
from noc.config import config
from noc.core.change.decorator import change
from noc.core.model.decorator import on_delete, on_save
from noc.core.model.mixins.by_id.document import DocumentByIdMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin

from .layer import Layer
from .object import Object
from .partials.objectconnectionitem import ObjectConnectionItem  # noqa: F401


@change
@on_save
@on_delete
class ObjectConnection(ModelIdMixin, DocumentByIdMixin, Document):
    """
    Inventory object connections
    """

    meta = {
        "collection": "objectconnections",
        "strict": False,
        "auto_create_index": False,
        "indexes": [("connection.object", "connection.name")],
    }
    _model_id = "inv.ObjectConnection"

    # 2 or more items
    connection = EmbeddedDocumentListField(ObjectConnectionItem)
    data = DictField()
    type = StringField(required=False)
    # Map
    layer = ReferenceField(Layer)
    line = LineStringField(auto_index=True)

    def __str__(self) -> str:
        conns = ", ".join(str(c) for c in self.connection)
        return f"<{conns}>"

    def iter_changed_datastream(self, changed_fields=None) -> Iterator[tuple[str, Any]]:
        if config.datastream.enable_managedobject:
            for c in self.connection:
                yield from c.object.iter_changed_datastream()

    def on_save(self) -> None:
        for c in self.connection:
            c.object.refresh_pop_links()

    def on_delete(self) -> None:
        for c in self.connection:
            c.object.refresh_pop_links()

    def clean(self) -> None:
        self.set_line()

    def set_line(self) -> None:
        if not self.layer:
            return
        if len(self.connection) != 2:
            self.line = None
            return
        o1 = self.connection[0].object
        o2 = self.connection[1].object
        if o1.point and o2.point and o1.point["coordinates"] != o2.point["coordinates"]:
            self.line = geojson.LineString(
                coordinates=[o1.point["coordinates"], o2.point["coordinates"]]
            )

    def p2p_get_other(self, object) -> tuple[Object | None, str | None]:
        """
        Return other side
        as object, name
        """
        for c in self.connection:
            if c.object != object:
                return c.object, c.name
        return None, None
