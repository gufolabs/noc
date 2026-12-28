# ----------------------------------------------------------------------
# Link loader
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.models.extnrilink import ExtNRILink

from ..models.link import Link
from .base import BaseLoader


class LinkLoader(BaseLoader):
    """
    Managed Object loader
    """

    name = "link"
    model = ExtNRILink
    data_model = Link

    discard_deferred = True

    def change_object(
        self,
        object_id,
        v,
        inc_changes=None,
        state=None,
        state_changed=None,
        mappings=None,
        **kwargs,
    ):
        v["link"] = None
        v["error"] = None
        v["warn"] = None
        return super().change_object(object_id, v)
