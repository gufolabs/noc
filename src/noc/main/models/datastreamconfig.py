# ----------------------------------------------------------------------
# DataStreamConfig Model
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Future imports
from __future__ import annotations

# Python modules
from collections.abc import Callable, Iterable
from typing import Any

# Third-party modules
from mongoengine.document import Document, EmbeddedDocument
from mongoengine.fields import BooleanField, EmbeddedDocumentListField, StringField

# NOC modules
from noc.core.model.mixins.by_id.document import DocumentByIdMixin
from noc.core.model.mixins.by_name.document import DocumentByNameMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.mongo.fields import PlainReferenceField
from noc.main.models.handler import Handler


class DSFormat(EmbeddedDocument):
    name = StringField()
    is_active = BooleanField()
    handler = PlainReferenceField(Handler)
    role = StringField()

    def __str__(self):
        return self.name


class DataStreamConfig(ModelIdMixin, DocumentByNameMixin, DocumentByIdMixin, Document):
    meta = {"collection": "datastreamconfigs", "strict": False, "auto_create_index": False}
    _model_id = "main.DataStreamConfig"

    name = StringField(unique=True, required=True)
    formats = EmbeddedDocumentListField(DSFormat)

    def __str__(self) -> str:
        return self.name

    def iter_formats(
        self,
    ) -> Iterable[tuple[str, Callable[[dict[str, Any]], Iterable[dict[str, Any]]]]]:
        for fmt in self.formats:
            if fmt.is_active:
                handler = fmt.handler.get_handler()
                if handler:
                    yield fmt.name, handler
