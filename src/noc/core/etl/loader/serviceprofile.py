# ----------------------------------------------------------------------
# ServiceProfile loader
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.models.serviceprofile import ServiceProfile as ServiceProfileModel
from noc.models.workflow import Workflow

from ..models.serviceprofile import ServiceProfile
from .base import BaseLoader

DEFAULT_WORKFLOW_NAME = "Service Default"


class ServiceProfileLoader(BaseLoader):
    """
    Service Profile loader
    """

    name = "serviceprofile"
    model = ServiceProfileModel
    data_model = ServiceProfile

    def clean(self, row):
        d = super().clean(row)
        if d.get("workflow"):
            d["workflow"] = Workflow.objects.get(name=d["workflow"])
        else:
            d["workflow"] = Workflow.objects.get(name=DEFAULT_WORKFLOW_NAME)
        return d
