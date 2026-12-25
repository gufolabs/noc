# ---------------------------------------------------------------------
# Prefix Table models
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from collections.abc import Iterable, Iterator

# Third-party modules
from django.db import models

# NOC modules
from noc.core.ip import IP

# NOC Modules
from noc.core.model.base import NOCModel
from noc.core.model.decorator import on_delete_check
from noc.core.model.mixins.by_id.model import ModelByIdMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin


@on_delete_check(
    check=[("main.Label", "match_prefixfilter.prefix_table")],
    delete=[
        ("main.PrefixTablePrefix", "table"),
    ],
    clean_lazy_labels="prefixfilter",
)
class PrefixTable(ModelIdMixin, ModelByIdMixin, NOCModel):
    """
    Attributes:
        name: Name
        description: Description
    """

    class Meta:
        db_table = "prefixtable"
        app_label = "main"
        ordering = ["name"]

    _model_id = "main.PrefixTable"

    name = models.CharField(max_length=128, unique=True)
    description = models.TextField(null=True, blank=True)

    def __str__(self) -> str:
        return str(self.name)

    def match(self, prefix: str):
        """
        Check the prefix is inside Prefix Table
        Args:
            prefix: Prefix
        """
        from .partials.prefixtableprefix import PrefixTablePrefix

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
        from .partials.prefixtableprefix import PrefixTablePrefix

        if isinstance(prefixes, str):
            prefixes = [prefixes]
        pp = [IP.prefix(prefix) for prefix in prefixes]
        match_prefixes = PrefixTablePrefix.objects.filter(afi=pp[0].afi).extra(
            where=[" OR ".join(["%s <<= prefix"] * len(prefixes))], params=prefixes
        )
        for pt in match_prefixes:
            yield pt.table, "<"

    @classmethod
    def iter_lazy_labels(cls, prefixes: str | list[str]) -> Iterator[str]:
        for pt, condition in cls.iter_match_prefix(prefixes):
            yield f"noc::prefixfilter::{pt.name}::{condition}"


def __getattr__(name: str) -> type:
    """Proxy auxiliary models that live in the partials subpackage."""
    if name == "PrefixTablePrefix":
        from .partials.prefixtableprefix import PrefixTablePrefix

        return PrefixTablePrefix
    msg = f"module {__name__!r} has no attribute {name!r}"
    raise AttributeError(msg)
