# ----------------------------------------------------------------------
# PrefixProfile Loader
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.models.prefixprofile import PrefixProfile
from noc.models.workflow import Workflow

from ..models.ipprefixprofile import IPPrefixProfile
from .base import BaseLoader

DEFAULT_WORKFLOW_NAME = "Default Resource"


class IPPrefixProfileLoader(BaseLoader):
    """
    Service Profile loader
    """

    name = "ipprefixprofile"
    model = PrefixProfile
    data_model = IPPrefixProfile

    def clean(self, row):
        d = super().clean(row)
        if d.get("workflow"):
            d["workflow"] = Workflow.objects.get(name=d["workflow"])
        else:
            d["workflow"] = Workflow.get_default_workflow("ip.Prefix")
        return d
