# ---------------------------------------------------------------------
# Object changes
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from mongoengine.document import Document

# NOC modules
from noc.core.model.mixins.model_id.base import ModelIdMixin

# NOC models
from noc.core.mongo.fields import PlainReferenceField

from .normativedocument import NormativeDocument


class Change(ModelIdMixin, Document):
    meta = {"collection": "changes", "strict": False, "auto_create_index": False}
    _model_id = "gis.Change"
    document: NormativeDocument | None = PlainReferenceField(NormativeDocument)
