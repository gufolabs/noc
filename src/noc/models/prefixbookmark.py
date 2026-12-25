# ---------------------------------------------------------------------
# PrefixBookmark model
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from operator import attrgetter

# Third-party modules
from django.db import models
from django.db.models import Q

# NOC modules
from noc.core.model.base import NOCModel
from noc.core.model.mixins.by_id.model import ModelByIdMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin

from .prefix import Prefix
from .user import User


class PrefixBookmark(ModelIdMixin, ModelByIdMixin, NOCModel):
    """
    User Bookmarks

    Attributes:
        user: User
        prefix: Prefix
    """

    class Meta:
        db_table = "prefixbookmark"
        app_label = "ip"
        unique_together = [("user", "prefix")]

    _model_id = "ip.PrefixBookmark"

    user: User = models.ForeignKey(User, on_delete=models.CASCADE)
    prefix: Prefix = models.ForeignKey(Prefix, on_delete=models.CASCADE)

    def __str__(self) -> str:
        return f"Bookmark at {self.prefix} for {self.user.username}"

    @classmethod
    def user_bookmarks(cls, user, vrf=None, afi=None):
        """
        Returns a prefixes bookmarked by user
        """
        q = Q(user=user)
        if vrf:
            if afi:
                q &= Q(prefix__vrf=vrf, prefix__afi=afi)
            else:
                q &= Q(prefix__vrf=vrf)
        return sorted([b.prefix for b in cls.objects.filter(q)], key=attrgetter("prefix"))
