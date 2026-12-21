# ----------------------------------------------------------------------
# Sync Purgatorium Job Class
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.scheduler.periodicjob import PeriodicJob
from noc.models.discoveredobject import sync_purgatorium
from noc.models.objectdiscoveryrule import ObjectDiscoveryRule


class SyncPurgatoriumJob(PeriodicJob):
    def handler(self, **kwargs) -> None:
        sync_purgatorium()

    def can_run(self):
        return bool(ObjectDiscoveryRule.objects.filter(is_active=True).first())

    def get_interval(self) -> int:
        """
        Returns next repeat interval
        """
        return 60
