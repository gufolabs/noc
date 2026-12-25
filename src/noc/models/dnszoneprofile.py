# ---------------------------------------------------------------------
# DNSZoneProfile model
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
from noc.core.model.decorator import on_delete_check, on_init
from noc.core.model.mixins.by_id.model import ModelByIdMixin
from noc.core.model.mixins.by_name.model import ModelByNameMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin

from .dnsserver import DNSServer
from .notificationgroup import NotificationGroup


@on_init
@change
@on_delete_check(check=[("dns.DNSZone", "profile")])
class DNSZoneProfile(ModelIdMixin, ModelByNameMixin, ModelByIdMixin, NOCModel):
    """
    DNS Zone profile is a set of common parameters, shared between zones.

    Attributes:
        notification_group: Notification group to use when zone group is not set
        name: Name
        zone_soa: SOA
        zone_contact: Contact
        zone_refresh: Refresh
        zone_retry: Retry
        zone_expire: Expire
        zone_ttl: TTL
        description: Description
        masters: Masters
        slaves: Slaves
    """

    class Meta:
        db_table = "dnszoneprofile"
        app_label = "dns"

    _model_id = "dns.DNSZoneProfile"

    name = models.CharField(max_length=32, unique=True)
    masters = models.ManyToManyField(
        DNSServer, related_name="masters", blank=True, db_table="dns_dnszoneprofile_masters"
    )
    slaves = models.ManyToManyField(
        DNSServer, related_name="slaves", blank=True, db_table="dns_dnszoneprofile_slaves"
    )
    zone_soa = models.CharField(max_length=64)
    zone_contact = models.CharField(max_length=64)
    zone_refresh = models.IntegerField(default=3600)
    zone_retry = models.IntegerField(default=900)
    zone_expire = models.IntegerField(default=86400)
    zone_ttl = models.IntegerField(default=3600)
    notification_group: NotificationGroup | None = models.ForeignKey(
        NotificationGroup,
        null=True,
        blank=True,
        on_delete=models.CASCADE,
    )
    description = models.TextField(blank=True, null=True)

    def __str__(self) -> str:
        return str(self.name)

    def iter_changed_datastream(self, changed_fields=None) -> Iterator[tuple[str, int]]:
        if not config.datastream.enable_dnszone:
            return
        for z in self.dnszone_set.all():
            yield from z.iter_changed_datastream(changed_fields=changed_fields)

    @property
    def authoritative_servers(self) -> list[DNSServer]:
        """
        Returns a list of DNSServer instances for all zone's master and
        slave servers
        """
        return list(self.masters.all()) + list(self.slaves.all())
