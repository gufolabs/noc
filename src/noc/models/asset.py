# ---------------------------------------------------------------------
# ASSet model
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import ClassVar

# Third-party modules
from django.contrib.postgres.fields import ArrayField
from django.db import models

# NOC modules
from noc.core.gridvcs.manager import GridVCSField

# NOC module
from noc.core.model.base import NOCModel
from noc.core.model.decorator import on_save
from noc.core.model.mixins.by_id.model import ModelByIdMixin
from noc.core.model.mixins.label import LabelMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.rpsl import rpsl_format

from .project import Project


@on_save
class ASSet(ModelIdMixin, ModelByIdMixin, NOCModel, LabelMixin):
    """
    Attributes:
        name: Name
        description: Description
        members: Members
        rpsl_header: RPSL Header
        rpsl_footer: RPSL Footer
        project: Project
    """

    class Meta:
        db_table = "asset"
        app_label = "peer"

    _model_id = "peer.ASSet"
    enable_setting: ClassVar[str | None] = "enable_assetpeer"

    name = models.CharField(max_length=32, unique=True)
    project: Project | None = models.ForeignKey(
        Project,
        null=True,
        blank=True,
        related_name="asset_set",
        on_delete=models.CASCADE,
    )
    description = models.CharField(max_length=64)
    members = models.TextField(null=True, blank=True)
    rpsl_header = models.TextField(null=True, blank=True)
    rpsl_footer = models.TextField(null=True, blank=True)
    labels = ArrayField(models.CharField(max_length=250), blank=True, null=True, default=list)
    effective_labels = ArrayField(
        models.CharField(max_length=250), blank=True, null=True, default=list
    )
    rpsl = GridVCSField("rpsl_asset")

    def __str__(self) -> str:
        return str(self.name)

    @property
    def member_list(self):
        if self.members is None:
            return []
        return sorted(
            self.members.replace(",", " ").replace("\n", " ").replace("\r", " ").upper().split()
        )

    def get_rpsl(self):
        sep = f"remark: {'-' * 72}"
        s = []
        s.append(f"as-set: {self.name}")
        if self.rpsl_header:
            s += self.rpsl_header.split("\n")
        for m in self.member_list:
            s.append(f"members: {m}")
        if self.rpsl_footer:
            s.append(sep)
            s += self.rpsl_footer.split("\n")
        return rpsl_format("\n".join(s))

    def touch_rpsl(self) -> None:
        c_rpsl = self.rpsl.read()
        n_rpsl = self.get_rpsl()
        if c_rpsl == n_rpsl:
            return  # Not changed
        self.rpsl.write(n_rpsl)

    def on_save(self) -> None:
        self.touch_rpsl()
