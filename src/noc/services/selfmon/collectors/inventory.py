# ----------------------------------------------------------------------
# Inventory Collector
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.models.interface import Interface
from noc.models.link import Link
from noc.models.subinterface import SubInterface

from .base import BaseCollector


class InventoryObjectCollector(BaseCollector):
    name = "inventory"

    def iter_metrics(self):
        # @todo by POOL / Adm Domain
        yield ("inventory_iface_count",), Interface.objects.filter().count()
        yield ("inventory_iface_physical_count",), Interface.objects.filter(type="physical").count()
        yield ("inventory_link_count",), Link.objects.filter().count()
        yield ("inventory_subinterface_count",), SubInterface.objects.filter().count()
