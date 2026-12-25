# ----------------------------------------------------------------------
# UserAccess model
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from functools import reduce

# Third-party modules
from django.db import models
from django.db.models import Q

# NOC modules
from noc.core.model.base import NOCModel
from noc.core.model.mixins.by_id.model import ModelByIdMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin

from .administrativedomain import AdministrativeDomain
from .groupaccess import GroupAccess
from .user import User


class UserAccess(ModelIdMixin, ModelByIdMixin, NOCModel):
    """
    Attributes:
        user: User
    """

    class Meta:
        db_table = "useraccess"
        app_label = "sa"
        ordering = ["user"]

    _model_id = "sa.UserAccess"

    user: User = models.ForeignKey(User, on_delete=models.CASCADE)
    administrative_domain: AdministrativeDomain | None = models.ForeignKey(
        AdministrativeDomain, null=True, blank=True, on_delete=models.CASCADE
    )

    def __str__(self) -> str:
        r = [f"user={self.user.username}"]
        if self.administrative_domain:
            r.append(f"domain={self.administrative_domain.name}")
        return f"({', '.join(r)})"

    @classmethod
    def Q(cls, user):
        """
        Returns Q object for user access
        """
        if user.is_superuser:
            return Q()  # All objects
        # Build Q for user access
        uq = []
        domains = set()
        for a in UserAccess.objects.filter(user=user):
            if a.administrative_domain:
                domains.update(AdministrativeDomain.get_nested_ids(a.administrative_domain))
        for a in GroupAccess.objects.filter(group__in=user.groups.all()):
            if a.administrative_domain:
                domains.update(AdministrativeDomain.get_nested_ids(a.administrative_domain))
        if domains:
            uq.append(Q(administrative_domain__in=list(domains)))
        if uq:
            q = reduce(lambda x, y: x | y, uq)
        else:
            q = Q(id__in=[])  # False
        return q

    @classmethod
    def get_domains(cls, user):
        if user.is_superuser:
            return [a.id for a in AdministrativeDomain.objects.all().only("id")]
        domains = set()
        for a in UserAccess.objects.filter(user=user, administrative_domain__isnull=False):
            domains.update(AdministrativeDomain.get_nested_ids(a.administrative_domain))
        for a in GroupAccess.objects.filter(
            group__in=user.groups.all(), administrative_domain__isnull=False
        ):
            domains.update(AdministrativeDomain.get_nested_ids(a.administrative_domain))
        return list(domains)
