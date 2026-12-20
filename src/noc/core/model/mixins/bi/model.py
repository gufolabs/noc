# ----------------------------------------------------------------------
# BI sync mixin for Django models
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

"""
bi_id field support for Django models.

This module imports Django only, never MongoEngine.
"""

# Third-party modules
from django.db import models

from .base import BiSyncMixin, new_bi_id


class ModelBiSyncMixin(BiSyncMixin, models.Model):
    """
    bi_id field support for Django models.

    The mixin is an abstract model, so the field is registered in the
    concrete model _meta. When inheriting, the mixin must be listed
    before the NOCModel base class so that its field takes precedence
    in the method resolution order.

    Attributes:
        bi_id: Unique, non-null BI identifier with auto-generated default

    Example:
        class Address(ModelBiSyncMixin, NOCModel):
            name = models.CharField(max_length=64)
    """

    bi_id: int = models.BigIntegerField(unique=True, null=False, default=new_bi_id)

    class Meta:
        abstract = True
