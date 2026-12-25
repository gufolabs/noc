# ----------------------------------------------------------------------
# Community Model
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

from .communitytype import CommunityType


class Community(ModelIdMixin, ModelByIdMixin, NOCModel):
    """
    Attributes:
        community: Community
        description: Description
        type: Type
    """

    class Meta:
        db_table = "community"
        app_label = "peer"

    _model_id = "peer.Community"

    community = models.CharField(max_length=20, unique=True)
    type: CommunityType = models.ForeignKey(CommunityType, on_delete=models.CASCADE)
    description = models.TextField()

    def __str__(self) -> str:
        return str(self.community)
