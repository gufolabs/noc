# ----------------------------------------------------------------------
# BI sync mixin for MongoEngine documents
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

"""
bi_id field support for MongoEngine documents.

This module imports MongoEngine only, never Django.
"""

# Third-party modules
from mongoengine.fields import LongField

from .base import BiSyncMixin, new_bi_id


class DocumentBiSyncMixin(BiSyncMixin):
    """
    bi_id field support for MongoEngine documents.

    When inheriting, the mixin must be listed before the Document base
    class so that its field and lookup methods take precedence in the
    method resolution order.

    Attributes:
        bi_id: Unique, required BI identifier with auto-generated default

    Example:
        class EventClass(DocumentBiSyncMixin, Document):
            name = StringField(required=True)
    """

    bi_id: int = LongField(unique=True, required=True, default=new_bi_id)
