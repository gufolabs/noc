# ---------------------------------------------------------------------
# Peer model
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Future imports
from __future__ import annotations

# Python modules
import datetime as dt
import logging
import re
from collections.abc import Iterator
from typing import TYPE_CHECKING, ClassVar

# Third-party modules
from django.contrib.postgres.fields import ArrayField
from django.db.models import (
    CASCADE,
    SET_NULL,
    BigIntegerField,
    CharField,
    DateTimeField,
    ForeignKey,
    IntegerField,
    TextField,
)

# NOC modules
from noc.config import config
from noc.core.bgp import BGPState
from noc.core.change.decorator import change
from noc.core.gridvcs.manager import GridVCSField
from noc.core.model.base import NOCModel
from noc.core.model.decorator import on_save
from noc.core.model.fields import DocumentReferenceField, INETField
from noc.core.model.mixins.by_id.model import ModelByIdMixin
from noc.core.model.mixins.label import LabelMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.mx import MX_PROFILE_ID, MessageType, send_message
from noc.core.wf.decorator import workflow

from .asn import AS
from .peeringpoint import PeeringPoint
from .peerprofile import PeerProfile
from .project import Project
from .state import State

if TYPE_CHECKING:  # for annotations
    from .managedobject import ManagedObject

logger = logging.getLogger(__name__)


@workflow
@change
@on_save
class Peer(ModelIdMixin, ModelByIdMixin, NOCModel, LabelMixin):
    """
    BGP Peering session

    Attributes:
        state_changed: State Changed
        expired: Expired
        last_seen: Last Seen
        first_discovered: First Discovered
        oper_status_change: Oper Status Last Changed
        local_ip: Local IP
        local_backup_ip: Local Backup IP
        remote_asn: Remote AS
        remote_ip: Remote IP
        remote_backup_ip: Remote Backup IP
        import_filter: Import filter
        local_pref: Local Pref
        import_med: Import MED
        export_med: Export MED
        export_filter: Export filter
        description: Description
        rpsl_remark: RPSL Remark
        tt: TT
        communities: Import Communities
        max_prefixes: Max. Prefixes
        import_filter_name: Import Filter Name
        export_filter_name: Export Filter Name
        profile: Peer Profile
        project: Project
        managed_object: Managed Object
        peering_point: Peering Point
        local_asn: Local AS
    """

    class Meta:
        db_table = "peer"
        app_label = "peer"

    _model_id = "peer.Peer"
    enable_setting: ClassVar[str | None] = "enable_peer"

    profile: PeerProfile = ForeignKey(
        PeerProfile,
        on_delete=CASCADE,
        default=PeerProfile.get_default_profile,
    )
    project: Project | None = ForeignKey(
        Project,
        null=True,
        blank=True,
        related_name="peer_set",
        on_delete=CASCADE,
    )
    managed_object: ManagedObject | None = ForeignKey(
        "sa.ManagedObject",
        null=True,
        blank=True,
        on_delete=SET_NULL,
        help_text="Set if address belongs to the Managed Object's interface",
    )
    # Workflow
    state: State = DocumentReferenceField(State, null=True, blank=True)
    # Last state change
    state_changed = DateTimeField(null=True, blank=True)
    # Timestamp expired
    expired = DateTimeField(null=True, blank=True)
    # Timestamp of last seen
    last_seen = DateTimeField(null=True, blank=True)
    # Timestamp of first discovery
    first_discovered = DateTimeField(null=True, blank=True)
    oper_status: int | None = IntegerField(
        choices=[
            (1, "idle"),
            (2, "connect"),
            (3, "active"),
            (4, "opensent"),
            (5, "openconfirm"),
            (6, "established"),
        ],
        null=True,
    )
    oper_status_change = DateTimeField(null=True, blank=True)
    # RPSL Settings
    peering_point: PeeringPoint | None = ForeignKey(
        PeeringPoint, on_delete=CASCADE, null=True, blank=True
    )
    local_asn: AS = ForeignKey(AS, on_delete=CASCADE)
    local_ip = INETField(null=True, blank=True)
    local_backup_ip = INETField(null=True, blank=True)
    remote_asn = BigIntegerField(null=True, blank=True)
    remote_ip = INETField()
    remote_backup_ip = INETField(null=True, blank=True)
    import_filter = CharField(max_length=64, default="any")
    # Override PeerProfile.local_pref
    local_pref: int | None = IntegerField(null=True, blank=True)
    # Override PeerProfile.import_med
    import_med: int | None = IntegerField(blank=True, null=True)
    # Override PeerGroup.export_med
    export_med: int | None = IntegerField(blank=True, null=True)
    export_filter = CharField(max_length=64, default="any")
    description = TextField(null=True, blank=True)
    # Peer remark to be shown in RPSL
    rpsl_remark = CharField(max_length=64, null=True, blank=True)
    tt = IntegerField(blank=True, null=True)
    # In addition to PeerProfile.communities
    # and PeeringProfile.communities
    communities = CharField(max_length=128, blank=True, null=True)
    max_prefixes = IntegerField(default=100)
    import_filter_name: str | None = CharField(max_length=64, blank=True, null=True)
    export_filter_name: str | None = CharField(max_length=64, blank=True, null=True)
    labels = ArrayField(CharField(max_length=250), blank=True, null=True, default=list)
    effective_labels = ArrayField(CharField(max_length=250), blank=True, null=True, default=list)

    rpsl = GridVCSField("rpsl_peer")

    def __str__(self) -> str:
        if self.peering_point:
            return f" {self.remote_asn} ({self.remote_ip}@{self.peering_point.hostname})"
        return f" {self.remote_asn} ({self.remote_ip})"

    @property
    def name(self) -> str:
        return str(self)

    def iter_changed_datastream(self, changed_fields=None) -> Iterator[tuple[str, int]]:
        if config.datastream.enable_peer:
            yield "peer", self.id

    def save(self, *args, **kwargs) -> None:
        if self.import_filter_name is not None and not self.import_filter_name.strip():
            self.import_filter_name = None
        if self.export_filter_name is not None and not self.export_filter_name.strip():
            self.export_filter_name = None
        super().save(*args, **kwargs)
        if self.peering_point:
            self.touch_rpsl()

    @property
    def all_communities(self) -> str:
        r = {}
        if not self.peering_point:
            return ""
        for cl in [
            self.peering_point.communities,
            self.profile.get_data("communities"),
            self.communities,
        ]:
            if cl is None:
                continue
            for c in cl.replace(",", " ").split():
                r[c] = None
        c = sorted(r.keys())
        return " ".join(c)

    def get_rpsl(self) -> str:
        if not self.peering_point:
            return ""
        s = f"import: from AS{int(self.remote_asn)}"
        s += f" at {self.peering_point.hostname}"
        actions = []
        local_pref = self.effective_local_pref
        if local_pref:
            # Select pref meaning
            if config.peer.rpsl_inverse_pref_style:
                pref = 65535 - local_pref  # RPSL style
            else:
                pref = local_pref
            actions.append(f"pref={int(pref)};")
        import_med = self.effective_import_med
        if import_med:
            actions.append(f"med={int(import_med)};")
        if actions:
            s += " action " + " ".join(actions)
        s += f" accept {self.import_filter}\n"
        actions = []
        export_med = self.effective_export_med
        if export_med:
            actions.append(f"med={int(export_med)};")
        s += f"export: to AS{self.remote_asn} at {self.peering_point.hostname}"
        if actions:
            s += " action " + " ".join(actions)
        s += f" announce {self.export_filter}"
        return s

    def get_effective_peer_data(self, name: str) -> str | None:
        """Getting effective peer attribute by name"""

    @property
    def effective_max_prefixes(self) -> int:
        if self.max_prefixes:
            return self.max_prefixes
        if self.profile.max_prefixes:
            return self.profile.max_prefixes
        return 0

    @property
    def effective_local_pref(self) -> int:
        """Effective localpref: Peer specific or PeerGroup inherited"""
        if self.local_pref is not None:
            return self.local_pref
        return self.profile.get_data("local_pref")

    @property
    def effective_import_med(self):
        """Effective import med: Peer specific or PeerGroup inherited"""
        if self.import_med is not None:
            return self.import_med
        return self.profile.get_data("import_med")

    @property
    def effective_export_med(self):
        """Effective export med: Peer specific or PeerGroup inherited"""
        if self.export_med is not None:
            return self.export_med
        return self.profile.get_data("export_med")

    @classmethod
    def get_peer(cls, address: str) -> Peer | None:
        """
        Get peer by address
        Attrs:
            address: Remote address
        Return: Peer instance or None
        """
        data = list(
            Peer.objects.filter().extra(
                where=["host(remote_ip)=%s OR host(remote_backup_ip)=%s"], params=[address, address]
            )
        )
        if data:
            return data[0]
        return None

    @classmethod
    def get_component(cls, managed_object, peer=None, **kwargs) -> Peer | None:
        if peer:
            return Peer.get_peer(peer)

    def touch_rpsl(self) -> None:
        c_rpsl = self.rpsl.read()
        n_rpsl = self.get_rpsl()
        if c_rpsl == n_rpsl:
            return  # Not changed
        self.rpsl.write(n_rpsl)

    def on_save(self) -> None:
        if self.peering_point:
            self.touch_rpsl()

    def get_partner_object(self) -> ManagedObject | None:
        """Search ManagedObject by Remote asn"""
        from .managedobject import ManagedObject
        from .subinterface import SubInterface

        mo = ManagedObject.objects.filter(address=self.remote_ip).first()
        if mo:
            return mo
        si = SubInterface.objects.filter(ipv4_addresses=re.compile(str(self.remote_ip))).first()
        if si:
            return si.managed_object
        return None

    def set_oper_status(self, status: BGPState, timestamp: dt.datetime | None = None) -> None:
        """
        Set Operational Status for Service
        Args:
            status: New status
            timestamp: Time when status changed
        """
        # Check state on is_productive
        # if not self.state.is_productive:
        #    return
        current = BGPState(self.oper_status) if self.oper_status else None
        if current == status:
            logger.debug("[%s] Status is same. Skipping", self.id)
            return
        now = dt.datetime.now().replace(microsecond=0)
        logger.info(
            "[%s] Change Peer status: %s -> %s",
            self.id,
            current,
            status,
        )
        timestamp = timestamp or now
        if self.oper_status_change and self.oper_status_change > timestamp:
            return
        self.__class__.objects.filter(id=self.id).update(
            oper_status=status.value, oper_status_change=timestamp
        )
        if self.profile.is_enabled_notification and self.oper_status is not None:
            logger.debug("Sending status change notification")
            headers = {}
            data = {}
            if self.managed_object:
                headers |= self.managed_object.get_mx_message_headers(self.effective_labels)
                data["managed_object"] = self.managed_object.get_message_context()
            # if self.profile.default_notification_group:
            #     headers[MX_NOTIFICATION_GROUP_ID] = str(
            #         self.profile.default_notification_group.id
            #     ).encode()
            headers[MX_PROFILE_ID] = str(self.profile.id).encode()
            send_message(
                data={
                    "name": self.name,
                    "description": self.description,
                    "local_as": self.local_asn.get_message_context(),
                    "local_ip": self.local_ip,
                    "remote_asn": self.remote_asn,
                    "remote_ip": self.remote_ip,
                    "profile": {"id": str(self.profile.id), "name": self.profile.name},
                    "status": status,
                    "from_status": current,
                },
                message_type=MessageType.PEER_STATUS_CHANGE,
                headers=headers,
            )
