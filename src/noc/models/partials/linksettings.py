# ---------------------------------------------------------------------
# LinkSettings
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    EmbeddedDocumentListField,
    StringField,
)

from ..types.mapsettings_consts import LC_NORMAL, LC_ROUNDED, LC_SMOOTH
from .vertexposition import VertexPosition


class LinkSettings(EmbeddedDocument):
    type = StringField()
    id = StringField()
    connector = StringField(
        choices=[(LC_NORMAL, "Normal"), (LC_SMOOTH, "Smooth"), (LC_ROUNDED, "Rounded")],
        default=LC_NORMAL,
    )
    vertices = EmbeddedDocumentListField(VertexPosition)

    def __str__(self) -> str:
        return f"{self.type}:{self.id}"
