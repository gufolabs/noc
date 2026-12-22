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

# NOC modules
from noc.models.partials.vertexposition import VertexPosition
from noc.models.types.mapsettings_consts import LC_NORMAL, LC_ROUNDED, LC_SMOOTH


class LinkSettings(EmbeddedDocument):
    type = StringField()
    id = StringField()
    connector = StringField(
        choices=[(LC_NORMAL, "Normal"), (LC_SMOOTH, "Smooth"), (LC_ROUNDED, "Rounded")],
        default=LC_NORMAL,
    )
    vertices = EmbeddedDocumentListField(VertexPosition)

    def __str__(self):
        return f"{self.type}:{self.id}"
