# ----------------------------------------------------------------------
# GroupAccess model
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.model.base import NOCModel
from noc.core.model.mixins.by_id.model import ModelByIdMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin

from .administrativedomain import AdministrativeDomain
from .group import Group


class GroupAccess(ModelIdMixin, ModelByIdMixin, NOCModel):
    """
    Attributes:
        group: Group
    """

    class Meta:
        db_table = "groupaccess"
        app_label = "sa"
        ordering = ["group"]

    _model_id = "sa.GroupAccess"

    group: Group = models.ForeignKey(Group, on_delete=models.CASCADE)
    administrative_domain: AdministrativeDomain | None = models.ForeignKey(
        AdministrativeDomain, null=True, blank=True, on_delete=models.CASCADE
    )

    def __str__(self) -> str:
        r = [f"group={self.group.name}"]
        if self.administrative_domain:
            r.append(f"domain={self.administrative_domain.name}")
        return f"({', '.join(r)})"
