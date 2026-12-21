# ---------------------------------------------------------------------
# Prefix Table models
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from collections.abc import Iterable

# Third-party modules
from django.db import models

# NOC modules
from noc.core.i18n import t
from noc.core.ip import IP

# NOC Modules
from noc.core.model.base import NOCModel
from noc.core.model.decorator import on_delete_check
from noc.core.model.fields import CIDRField
from noc.core.model.mixins.model_id.base import ModelIdMixin


@on_delete_check(
    check=[("main.Label", "match_prefixfilter.prefix_table")],
    clean_lazy_labels="prefixfilter",
)
class PrefixTable(ModelIdMixin, NOCModel):
    """
    Attributes:
        name: Name
        description: Description
    """

    class Meta:
        db_table = "main_prefixtable"
        app_label = "main"
        ordering = ["name"]

    _model_id = "main.PrefixTable"

    name = models.CharField(max_length=128, unique=True)
    description = models.TextField(null=True, blank=True)

    def __str__(self):
        return self.name

    def match(self, prefix: str):
        """
        Check the prefix is inside Prefix Table
        Args:
            prefix: Prefix
        """
        p = IP.prefix(prefix)
        return (
            PrefixTablePrefix.objects.filter(table=self, afi=p.afi)
            .extra(where=["%s <<= prefix"], params=[prefix])
            .exists()
        )

    def __contains__(self, other):
        """
        Usage:
        "prefix" in table
        """
        return self.match(other)

    @classmethod
    def iter_match_prefix(cls, prefixes: str | list[str]) -> Iterable[tuple[PrefixTable, str]]:
        if isinstance(prefixes, str):
            prefixes = [prefixes]
        pp = [IP.prefix(prefix) for prefix in prefixes]
        match_prefixes = PrefixTablePrefix.objects.filter(afi=pp[0].afi).extra(
            where=[" OR ".join(["%s <<= prefix"] * len(prefixes))], params=prefixes
        )
        for pt in match_prefixes:
            yield pt.table, "<"

    @classmethod
    def iter_lazy_labels(cls, prefixes: str | list[str]):
        for pt, condition in cls.iter_match_prefix(prefixes):
            yield f"noc::prefixfilter::{pt.name}::{condition}"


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
