# ---------------------------------------------------------------------
# PrefixTablePrefix
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.i18n import t
from noc.core.ip import IP
from noc.core.model.base import NOCModel
from noc.core.model.fields import CIDRField
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.models.prefixtable import PrefixTable


class PrefixTablePrefix(ModelIdMixin, NOCModel):
    """
    Attributes:
        afi: Address Family
        prefix: Prefix
        table: Prefix Table
    """

    class Meta:
        app_label = "main"
        db_table = "main_prefixtableprefix"
        unique_together = [("table", "afi", "prefix")]
        ordering = ["table", "afi", "prefix"]

    _model_id = "main.PrefixTablePrefix"

    table = models.ForeignKey(PrefixTable, on_delete=models.CASCADE)
    afi = models.CharField(max_length=1, choices=[("4", t("choice-ipv4")), ("6", t("choice-ipv6"))])
    prefix = CIDRField()

    def __str__(self):
        return f"{self.table.name} {self.prefix}"

    def save(self, *args, **kwargs):
        # Set AFI
        self.afi = IP.prefix(self.prefix).afi
        return super().save(*args, **kwargs)
