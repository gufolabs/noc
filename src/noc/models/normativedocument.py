# ---------------------------------------------------------------------
# Normative Document object
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from mongoengine.document import Document
from mongoengine.fields import DateField, StringField

# NOC modules
from noc.core.model.decorator import on_delete_check
from noc.core.model.mixins.by_id.document import DocumentByIdMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin


@on_delete_check(
    ignore=[
        ("gis.Change", "document"),
    ],
)
class NormativeDocument(ModelIdMixin, DocumentByIdMixin, Document):
    meta = {"collection": "normative_documents", "strict": False, "auto_create_index": False}
    _model_id = "gis.NormativeDocument"
    name = StringField()
    doc_date = DateField()
    number = StringField()
    # @todo: Type
