# ---------------------------------------------------------------------
# Organisation model
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.model.base import NOCModel
from noc.core.model.decorator import on_delete_check
from noc.core.model.mixins.by_id.model import ModelByIdMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin

from .maintainer import Maintainer

ORG_TYPE_CHOICES = [(x, x) for x in ("IANA", "RIR", "NIR", "LIR", "OTHER")]


@on_delete_check(check=[("peer.AS", "organisation")])
class Organisation(ModelIdMixin, ModelByIdMixin, NOCModel):
    """
    Attributes:
        organisation: Organisation
        org_name: Org. Name
        org_type: Org. Type
        address: Address
        mnt_ref: Mnt. Ref
    """

    class Meta:
        db_table = "organisation"
        app_label = "peer"

    _model_id = "peer.Organisation"

    # NIC Handle
    organisation = models.CharField(max_length=128, unique=True)
    # org-name:
    org_name = models.CharField(max_length=128)
    # org-type
    org_type = models.CharField(max_length=64, choices=ORG_TYPE_CHOICES)
    # address: will be prepended automatically for each line
    address = models.TextField()
    # mnt-ref
    mnt_ref: Maintainer = models.ForeignKey(Maintainer, on_delete=models.CASCADE)

    def __str__(self) -> str:
        return f" {self.organisation} ({self.org_name})"
