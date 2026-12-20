# ----------------------------------------------------------------------
# Network Segment loader
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from contextlib import suppress

# NOC modules
from noc.inv.models.networksegment import NetworkSegment as NetworkSegmentModel
from noc.inv.models.networksegmentprofile import NetworkSegmentProfile
from noc.sa.models.managedobject import ManagedObject

from ..models.networksegment import NetworkSegment
from .base import BaseLoader


class NetworkSegmentLoader(BaseLoader):
    """
    Network Segment loader
    """

    name = "networksegment"
    model = NetworkSegmentModel
    data_model = NetworkSegment
    model_mappings = {"profile": NetworkSegmentProfile}

    def purge(self) -> None:
        """
        Perform pending deletes
        """
        for r_id, msg in reversed(self.pending_deletes):
            self.logger.debug("Deactivating: %s", msg)
            self.c_delete += 1
            with suppress(self.model.DoesNotExist):
                # Already deleted
                for obj in ManagedObject.objects.filter(segment=self.mappings[r_id]):
                    obj.segment = NetworkSegmentModel.objects.get(name="ALL")
                    obj.save()
        self.pending_deletes = []
