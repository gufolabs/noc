# ----------------------------------------------------------------------
# CommunityType Model
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
# NOC models
from noc.core.model.base import NOCModel
from noc.core.model.decorator import on_delete_check
from noc.core.model.mixins.by_id.model import ModelByIdMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin


@on_delete_check(check=[("peer.Community", "type")])
class CommunityType(ModelIdMixin, ModelByIdMixin, NOCModel):
    """
    Attributes:
        name: Description
    """

    class Meta:
        db_table = "communitytype"
        app_label = "peer"

    _model_id = "peer.CommunityType"

    name = models.CharField(max_length=32, unique=True)

    def __str__(self) -> str:
        return str(self.name)
