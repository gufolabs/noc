# ---------------------------------------------------------------------
# KBEntryAttachment model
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

from .databasestorage import database_storage
from .kbentry import KBEntry


class KBEntryAttachment(ModelIdMixin, ModelByIdMixin, NOCModel):
    """
    Attachments

    Attributes:
        name: Name
        description: Description
        is_hidden: Is Hidden
        file: File
        kb_entry: KB Entry
    """

    class Meta:
        app_label = "kb"
        db_table = "kbentryattachment"
        unique_together = [("kb_entry", "name")]

    _model_id = "kb.KBEntryAttachment"

    kb_entry = models.ForeignKey(KBEntry, on_delete=models.CASCADE)
    name = models.CharField(max_length=256)
    description = models.CharField(max_length=256, null=True, blank=True)
    is_hidden = models.BooleanField(default=False)
    file = models.FileField(upload_to=KBEntry.upload_to, storage=database_storage)

    def __str__(self) -> str:
        return f"{int(self.kb_entry.id)}: {self.name}"

    def delete(self, using=None, keep_parents=False) -> tuple[int, dict[str, int]]:
        """
        Delete object on database storage too
        """
        result = super().delete(using=using, keep_parents=keep_parents)
        self.file.storage.delete(self.file.name)
        return result

    @property
    def size(self):
        """
        File size
        """
        s = self.file.storage.stat(self.file.name)
        if s:
            return s["size"]
        return None

    @property
    def mtime(self):
        """
        File mtime
        """
        s = self.file.storage.stat(self.file.name)
        if s:
            return s["mtime"]
        return None
