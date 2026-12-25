# ----------------------------------------------------------------------
# Group model
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Future imports
from __future__ import annotations

# Third-party modules
from django.db import models

# NOC modules
from noc.core.model.base import NOCModel
from noc.core.model.decorator import on_delete_check
from noc.core.model.mixins.by_id.model import ModelByIdMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin


@on_delete_check(
    check=[
        ("sa.GroupAccess", "group"),
        ("main.AuthLDAPDomain", "groups__group"),
        ("aaa.ModelProtectionProfile", "groups"),
    ]
)
class Group(ModelIdMixin, ModelByIdMixin, NOCModel):
    class Meta:
        app_label = "aaa"
        # Point to Django auth group table
        db_table = "group"
        ordering = ["name"]

    _model_id = "aaa.Group"

    name = models.CharField(max_length=80, unique=True)

    def __str__(self) -> str:
        return str(self.name)
