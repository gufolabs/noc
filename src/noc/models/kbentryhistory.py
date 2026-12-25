# ---------------------------------------------------------------------
# KBEntryHistory model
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


class KBEntryHistory(ModelIdMixin, ModelByIdMixin, NOCModel):
    """
    Modification History

    Attributes:
        timestamp: Timestamp
        diff: Diff
        kb_entry: KB Entry
        user: User
    """

    class Meta:
        app_label = "kb"
        db_table = "kbentryhistory"
        ordering = ("kb_entry", "timestamp")

    _model_id = "kb.KBEntryHistory"

    kb_entry: KBEntry = models.ForeignKey(KBEntry, on_delete=models.CASCADE)
    timestamp = models.DateTimeField(auto_now_add=True)
    user: User = models.ForeignKey(User, on_delete=models.CASCADE)
    diff = models.TextField()
