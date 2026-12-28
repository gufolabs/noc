# ----------------------------------------------------------------------
# Segment discovery job
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from typing import TYPE_CHECKING

# NOC modules
if TYPE_CHECKING:
    # NOC modules
    from noc.core.models.problem import ProblemItem

# NOC modules
from noc.core.span import Span
from noc.models.networksegment import NetworkSegment

from ..base import MODiscoveryJob
from .mac import MACDiscoveryCheck


class SegmentDiscoveryJob(MODiscoveryJob):
    model = NetworkSegment

    def handler(self, **kwargs) -> None:
        with Span(sample=0):
            MACDiscoveryCheck(self).run()

    def can_run(self) -> bool:
        return True

    def get_interval(self):
        if self.object:
            return self.object.profile.discovery_interval

    def get_failed_interval(self):
        if not self.object:
            return None
        return self.object.object_profile.discovery_interval

    def update_alarms(
        self,
        problems: list[ProblemItem],
        group_cls: str | None = None,
        group_reference: str | None = None,
    ) -> None:
        """
        Disable umbrella alarms creation
        """
