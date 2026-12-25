# ---------------------------------------------------------------------
# KBUserBookmark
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
from .user import User


class KBUserBookmark(ModelIdMixin, ModelByIdMixin, NOCModel):
    """
    User Bookmarks

    Attributes:
        user: User
        kb_entry: KBEntry
    """

    class Meta:
        app_label = "kb"
        db_table = "kbuserbookmark"
        unique_together = [("user", "kb_entry")]

    _model_id = "kb.KBUserBookmark"

    user: User = models.ForeignKey(User, on_delete=models.CASCADE)
    kb_entry: KBEntry = models.ForeignKey(KBEntry, on_delete=models.CASCADE)

    def __str__(self) -> str:
        return f"{self.user}: {self.kb_entry}"
