# ---------------------------------------------------------------------
# Database models for main module
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from pathlib import Path

# Third-party modules
from django.db import models

# NOC modules
from noc.core.model.base import NOCModel
from noc.core.model.mixins.by_id.model import ModelByIdMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.validators import check_extension, check_mimetype


class MIMEType(ModelIdMixin, ModelByIdMixin, NOCModel):
    """
    MIME Type mapping

    Attributes:
        extension: Extension
        mime_type: MIME Type
    """

    class Meta:
        app_label = "main"
        db_table = "mimetype"
        ordering = ["extension"]

    _model_id = "main.MIMEType"

    extension = models.CharField(max_length=32, unique=True, validators=[check_extension])
    mime_type = models.CharField(max_length=63, validators=[check_mimetype])

    def __str__(self) -> str:
        return f"{self.extension} -> {self.mime_type}"

    @classmethod
    def get_mime_type(cls, filename):
        """
        Determine MIME type from filename
        """
        ext = Path(filename).suffix
        try:
            m = MIMEType.objects.get(extension=ext.lower())
            return m.mime_type
        except MIMEType.DoesNotExist:
            return "application/octet-stream"
