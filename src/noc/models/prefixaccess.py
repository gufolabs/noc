# ---------------------------------------------------------------------
# PrefixAccess model
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from collections import defaultdict
from functools import reduce

# Third-party modules
from django.db import models
from django.db.models import Q

# NOC modules
from noc.core.model.base import NOCModel
from noc.core.model.fields import CIDRField
from noc.core.model.mixins.by_id.model import ModelByIdMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.model.sql import SQL
from noc.core.validators import check_ipv4_prefix, check_ipv6_prefix

from .types.afi import AFI_CHOICES
from .user import User
from .vrf import VRF


class PrefixAccess(ModelIdMixin, ModelByIdMixin, NOCModel):
    """
    Attributes:
        afi: Address Family
        prefix: Prefix
        can_view: Can View
        can_change: Can Change
        user: User
        vrf: VRF
    """

    class Meta:
        db_table = "prefixaccess"
        app_label = "ip"
        unique_together = [("user", "vrf", "afi", "prefix")]
        ordering = ["user", "vrf", "afi", "prefix"]

    _model_id = "ip.PrefixAccess"

    user: User = models.ForeignKey(User, on_delete=models.CASCADE)
    vrf: VRF = models.ForeignKey(VRF, on_delete=models.CASCADE)
    afi = models.CharField(max_length=1, choices=AFI_CHOICES)
    prefix = CIDRField()
    can_view = models.BooleanField(default=False)
    can_change = models.BooleanField(default=False)

    def __str__(self) -> str:
        perms = []
        if self.can_view:
            perms.append("View")
        if self.can_change:
            perms.append("Change")
        return (
            f"{self.user.username}: {self.vrf.name}({self.afi}): {self.prefix}: {', '.join(perms)}"
        )

    def clean(self) -> None:
        """
        Field validation
        """
        super().clean()
        # Check prefix is of AFI type
        if self.afi == "4":
            check_ipv4_prefix(self.prefix)
        elif self.afi == "6":
            check_ipv6_prefix(self.prefix)

    @classmethod
    def user_can_view(cls, user, vrf, afi, prefix) -> bool:
        """
        Check user has read access to prefix
        """
        if user.is_superuser:
            return True
        if isinstance(prefix, Prefix):
            prefix = prefix.prefix
        else:
            prefix = str(prefix)
        if "/" not in prefix:
            if afi == "4":
                prefix += "/32"
            else:
                prefix += "/128"
        return (
            PrefixAccess.objects.filter(vrf=vrf, afi=afi, user=user, can_view=True)
            .extra(where=["prefix >>= %s"], params=[prefix])
            .exists()
        )

    @classmethod
    def user_can_change(cls, user, vrf, afi, prefix) -> bool:
        """
        Check user has write access to prefix
        """
        if user.is_superuser:
            return True
        if isinstance(prefix, Prefix):
            prefix = prefix.prefix
        else:
            prefix = str(prefix)
        if "/" not in prefix:
            if afi == "4":
                prefix += "/32"
            else:
                prefix += "/128"
        return (
            PrefixAccess.objects.filter(vrf=vrf, afi=afi, user=user, can_change=True)
            .extra(where=["prefix >>= %s"], params=[prefix])
            .exists()
        )

    @classmethod
    def read_Q(cls, user, field: str = "prefix", table: str = ""):
        """
        Returns django Q with read restrictions.
        Q can be applied to prefix
        """
        if user.is_superuser:
            return Q()  # No restrictions
        vaccess = defaultdict(set)  # (vrf, afi) -> {prefix}
        for pa in PrefixAccess.objects.filter(user=user):
            vaccess[pa.vrf.id, pa.afi].add(pa.prefix)
        if not vaccess:
            return SQL("0 = 1")  # False
        stmt = []
        for vrf, afi in vaccess:
            stmt.extend(
                f"({f'{table}.vrf_id' if table else 'vrf_id'} = {vrf} AND "
                f"{f'{table}.afi' if table else 'afi'} = '{afi}' AND "
                f"{f'{table}.{field}' if table else field} <<= '{p}')"
                for p in vaccess[vrf, afi]
            )
        return SQL(reduce(lambda x, y: f"{x} OR {y}", stmt))


# Avoid circular references
from .prefix import Prefix
