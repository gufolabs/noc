# ----------------------------------------------------------------------
# L2Domain Profile
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Future imports

# Python modules
import itertools
from threading import Lock
from typing import ClassVar, Self, cast

# Third-party modules
import cachetools
from mongoengine.document import Document
from mongoengine.errors import ValidationError
from mongoengine.fields import (
    EmbeddedDocumentListField,
    ListField,
    ReferenceField,
    StringField,
)

# NOC modules
from noc.core.change.decorator import change
from noc.core.model.decorator import on_delete_check
from noc.core.model.mixins.bi.document import DocumentBiSyncMixin
from noc.core.model.mixins.by_id.document import DocumentByIdMixin
from noc.core.model.mixins.label import LabelMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.mongo.fields import ForeignKeyField, PlainReferenceField

from .partials.l2domainprofile_poolitem import PoolItem  # noqa: F401
from .remotesystem import RemoteSystem
from .style import Style
from .vlanfilter import VLANFilter
from .vlanprofile import VLANProfile
from .vlantemplate import VLANTemplate
from .workflow import Workflow

id_lock = Lock()


@change
@on_delete_check(check=[("vc.L2Domain", "profile")])
class L2DomainProfile(ModelIdMixin, DocumentByIdMixin, DocumentBiSyncMixin, Document, LabelMixin):
    meta = {
        "collection": "l2domainprofiles",
        "strict": False,
        "auto_create_index": False,
        "indexes": ["labels"],
    }
    _model_id = "vc.L2DomainProfile"
    enable_setting: ClassVar[str | None] = "enable_l2domain"

    name = StringField(unique=True, required=True)
    description = StringField()
    # L2Domain workflow
    workflow: Workflow = PlainReferenceField(Workflow, required=True)
    style: Style | None = ForeignKeyField(Style)
    pools = EmbeddedDocumentListField(PoolItem)
    vlan_template = ReferenceField(VLANTemplate)
    default_vlan_profile = ReferenceField(VLANProfile, required=False)
    # Discovery settings
    vlan_discovery_policy = StringField(
        choices=[
            ("D", "Disable"),
            ("E", "Enable"),
            ("S", "Status Only"),
        ],
        default="E",
    )
    vlan_discovery_filter = ReferenceField(VLANFilter)  # local_filter
    provisioning_policy: str = StringField(
        choices=[("D", "Disable"), ("E", "Enable"), ("M", "Manual"), ("A", "Add Only")],
        default="D",
    )
    # local_filter
    # Labels
    labels = ListField(StringField())
    effective_labels = ListField(StringField())
    # Integration with external NRI and TT systems
    # Reference to remote system object has been imported from
    remote_system: RemoteSystem | None = PlainReferenceField(RemoteSystem)
    # Object id in remote system
    remote_id = StringField()

    _default_cache = cachetools.TTLCache(maxsize=100, ttl=60)

    DEFAULT_PROFILE_NAME = "default"
    DEFAULT_WORKFLOW_NAME = "Default Resource"

    def __str__(self) -> str:
        return self.name

    @classmethod
    @cachetools.cached(_default_cache, lock=id_lock)
    def get_default_profile(cls) -> Self:
        l2p = L2DomainProfile.objects.filter(name=cls.DEFAULT_PROFILE_NAME).first()
        if not l2p:
            l2p = cls(
                name=cls.DEFAULT_PROFILE_NAME,
                workflow=Workflow.objects.filter(name=cls.DEFAULT_WORKFLOW_NAME).first(),
            )
            l2p.save()
        return cast("Self", l2p)

    def clean(self) -> None:
        if self.vlan_template and self.vlan_template.type != "l2domain":
            msg = "Only l2domain VLAN Template type may be assign"
            raise ValidationError(msg)
        pools = [v.pool.id for v in self.pools]
        if len(pools) != len(set(pools)):
            msg = "Resource Pools must by unique"
            raise ValidationError(msg)
        vlan_filters = list(
            itertools.chain.from_iterable(
                [v.vlan_filter.include_vlans for v in self.pools if v.vlan_filter]
            )
        )
        if vlan_filters and len(vlan_filters) != len(set(vlan_filters)):
            msg = "VLAN Filter overlapped"
            raise ValidationError(msg)

    def get_css_class(self) -> str | None:
        return self.style.get_css_class() if self.style else None
