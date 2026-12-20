# ----------------------------------------------------------------------
# IP VRF Loader
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from contextlib import suppress

# NOC modules
from noc.ip.models.prefix import Prefix

from ..models.ipprefix import IPPrefix
from .base import BaseLoader


class IPPrefixLoader(BaseLoader):
    """
    IP Prefix Loader
    """

    name = "ipprefix"
    model = Prefix
    data_model = IPPrefix
    ignore_unique = {"bi_id", "ipv6_transition"}

    workflow_delete_event = "remove"
    workflow_state_sync = True
    unique_index = ("vrf", "afi", "prefix")

    def purge(self) -> None:
        """
        Perform pending deletes
        """
        for r_id, msg in reversed(self.pending_deletes):
            self.logger.debug("Deactivating: %s", msg)
            self.c_delete += 1
            with suppress(self.model.DoesNotExist):
                # Already deleted
                obj = self.model.objects.get(pk=self.mappings[r_id])
                obj.fire_event("expired")
        self.pending_deletes = []
