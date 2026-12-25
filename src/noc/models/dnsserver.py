# ---------------------------------------------------------------------
# DNSServer model
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Future imports
from __future__ import annotations

# Python modules
from collections.abc import Iterator

# Third-party modules
from django.db import models

# NOC modules
from noc.config import config
from noc.core.change.decorator import change
from noc.core.model.base import NOCModel
from noc.core.model.decorator import on_init
from noc.core.model.fields import INETField
from noc.core.model.mixins.by_id.model import ModelByIdMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin

# Third-party modules modules


@on_init
@change
class DNSServer(ModelIdMixin, ModelByIdMixin, NOCModel):
    """
    DNS Server is an database object representing real DNS server.
    Args:
        name: Unique DNS server name (usually, FQDN)
        ip: Server's IP address
        description: Optional description

    Attributes:
        name: Name
        ip: IP
        description: Description
    """

    class Meta:
        db_table = "dnsserver"
        app_label = "dns"

    _model_id = "dns.DNSServer"

    name = models.CharField(max_length=64, unique=True)
    ip = INETField(null=True, blank=True)
    description = models.CharField(max_length=128, blank=True, null=True)

    def __str__(self) -> str:
        return str(self.name)

    def iter_changed_datastream(self, changed_fields=None) -> Iterator[tuple[str, int]]:
        if not config.datastream.enable_dnszone:
            return
        for zp in self.masters.all():
            for ds, id in zp.iter_changed_datastream(changed_fields=changed_fields):
                yield ds, id
        for zp in self.slaves.all():
            for ds, id in zp.iter_changed_datastream(changed_fields=changed_fields):
                yield ds, id
