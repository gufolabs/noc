# ---------------------------------------------------------------------
# KBGlobalBookmark
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.model.base import NOCModel
from noc.core.model.mixins.by_id.model import ModelByIdMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin

from .kbentry import KBEntry


class KBGlobalBookmark(ModelIdMixin, ModelByIdMixin, NOCModel):
    """
    Global Bookmarks
    @todo: Replace with boolean flag in KBEntry

    Attributes:
        kb_entry: KBEntry
    """

    class Meta:
        app_label = "kb"
        db_table = "kbglobalbookmark"

    _model_id = "kb.KBGlobalBookmark"

    kb_entry: KBEntry = models.ForeignKey(KBEntry, unique=True, on_delete=models.CASCADE)

    def __str__(self) -> str:
        return str(self.kb_entry)
