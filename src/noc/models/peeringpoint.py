# ---------------------------------------------------------------------
# PeeringPoint model
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.model.base import NOCModel
from noc.core.model.decorator import on_delete_check
from noc.core.model.fields import DocumentReferenceField
from noc.core.model.mixins.by_id.model import ModelByIdMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.rpsl import rpsl_format

from .asn import AS
from .notificationgroup import NotificationGroup
from .profile import Profile


@on_delete_check(check=[("peer.Peer", "peering_point"), ("peer.PrefixListCache", "peering_point")])
class PeeringPoint(ModelIdMixin, ModelByIdMixin, NOCModel):
    """
    Attributes:
        hostname: FQDN
        location: Location
        router_id: Router-ID
        communities: Import Communities
        enable_prefix_list_provisioning: Enable Prefix-List Provisioning
        local_as: Local AS
        prefix_list_notification_group: Prefix List Notification Group
    """

    class Meta:
        db_table = "peeringpoint"
        app_label = "peer"

    _model_id = "peer.PeeringPoint"

    # @todo: Replace with managed object
    hostname = models.CharField(max_length=64, unique=True)
    location = models.CharField(max_length=64, blank=True, null=True)
    local_as: AS = models.ForeignKey(AS, on_delete=models.CASCADE)
    router_id = models.GenericIPAddressField(unique=True, protocol="IPv4")
    # @todo: Replace with managed object
    profile: Profile = DocumentReferenceField(Profile, null=False, blank=False)
    communities = models.CharField(max_length=128, blank=True, null=True)
    enable_prefix_list_provisioning = models.BooleanField(default=False)
    prefix_list_notification_group: NotificationGroup | None = models.ForeignKey(
        NotificationGroup,
        null=True,
        blank=True,
        on_delete=models.CASCADE,
    )

    def __str__(self) -> str:
        if self.location:
            return f" {self.hostname} ({self.location})"
        return str(self.hostname)

    @property
    def generated_prefix_lists(self):
        """
        Returns a list of (prefix-list-name, rpsl-filter)
        """
        pls = {}
        for pr in self.peer_set.all():
            if pr.import_filter_name:
                pls[pr.import_filter_name] = pr.import_filter
            if pr.export_filter_name:
                pls[pr.export_filter_name] = pr.export_filter
        return list(pls.items())

    @property
    def rpsl(self):
        ifaddrs = set()
        peers = {}
        for p in self.peer_set.all():
            ifaddrs.add(p.local_ip)
            peers[p.remote_ip, p.remote_asn] = None
            if p.local_backup_ip and p.remote_backup_ip:
                ifaddrs.add(p.local_backup_ip)
                peers[p.remote_backup_ip, p.remote_asn] = None
        s = []
        s.append(f"inet-rtr: {self.hostname}")
        s.append(f"local-as: AS{int(self.local_as.asn)}")
        for ip in sorted(ifaddrs):
            if "/" in ip:
                ip, masklen = ip.split("/")
            else:
                masklen = "30"
            s.append(f"ifaddr: {ip} masklen {masklen}")
        for remote_ip, remote_as in sorted(peers, key=lambda x: x[0]):
            if "/" in remote_ip:
                remote_ip, masklen = remote_ip.split("/")
            s.append(f"peer: BGP4 {remote_ip} asno({remote_as})")
        return rpsl_format("\n".join(s))
