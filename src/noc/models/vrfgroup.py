# ---------------------------------------------------------------------
# VRFGroup model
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
from noc.core.i18n import t
from noc.core.model.base import NOCModel
from noc.core.model.decorator import on_delete_check
from noc.core.model.mixins.by_id.model import ModelByIdMixin
from noc.core.model.mixins.label import LabelMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin


@on_delete_check(check=[("ip.VRF", "vrf_group")])
class VRFGroup(ModelIdMixin, ModelByIdMixin, NOCModel, LabelMixin):
    """
    Group of VRFs with common properties

    Attributes:
        name: Unique VRF Group name
        address_constraint: Address Constraint
        description: Description
    """

    class Meta:
        db_table = "vrfgroup"
        app_label = "ip"
        ordering = ["name"]

    _model_id = "ip.VRFGroup"
    enable_setting: ClassVar[str | None] = "enable_vrfgroup"

    name = models.CharField(unique=True, max_length=64)
    address_constraint = models.CharField(
        max_length=1,
        choices=[
            ("V", t("choice-addresses-unique-per-vrf")),
            ("G", t("choice-addresses-unique-per-vrf-group")),
        ],
        default="V",
    )
    description = models.TextField(blank=True, null=True)
    # Labels
    labels = ArrayField(models.CharField(max_length=250), blank=True, null=True, default=list)
    effective_labels = ArrayField(
        models.CharField(max_length=250), blank=True, null=True, default=list
    )

    def __str__(self) -> str:
        return self.name
