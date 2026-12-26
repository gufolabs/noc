# ---------------------------------------------------------------------
# Interface Profile models
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Future imports

# Python modules
from collections.abc import Callable, Iterator
from functools import partial
from threading import Lock, RLock
from typing import ClassVar, Self

# Third-party modules
import cachetools
from bson import ObjectId
from mongoengine.document import Document
from mongoengine.fields import (
    BooleanField,
    EmbeddedDocumentListField,
    IntField,
    ListField,
    StringField,
)
from pymongo import ReadPreference

# NOC modules
from noc.config import config
from noc.core.caps.types import CapsConfig
from noc.core.change.decorator import change
from noc.core.matcher import build_matcher
from noc.core.model.decorator import on_delete_check, on_init
from noc.core.model.mixins.bi.document import DocumentBiSyncMixin
from noc.core.model.mixins.by_id.document import DocumentByIdMixin
from noc.core.model.mixins.by_name.document import DocumentByNameMixin
from noc.core.model.mixins.label import LabelMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.mongo.fields import ForeignKeyField, PlainReferenceField

from .handler import Handler
from .ifdescpatterns import IfDescPatterns
from .interfacevalidationpolicy import InterfaceValidationPolicy
from .notificationgroup import NotificationGroup
from .partials.capssettings import CapsSettings
from .partials.interfaceprofile_matchrule import MatchRule  # noqa: F401
from .partials.interfaceprofilemetrics import InterfaceProfileMetrics  # noqa: F401
from .remotesystem import RemoteSystem
from .style import Style
from .types.interfaceprofile_metricconfig import MetricConfig  # noqa: F401
from .workflow import Workflow

id_lock = Lock()
ips_lock = RLock()
metrics_lock = Lock()

NON_DISABLED_METRIC_TYPE = {"Interface | Status | Oper", "Interface | Status | Admin"}


@on_init
@change(audit=True)
@on_delete_check(
    check=[
        ("inv.Interface", "profile"),
        ("inv.SubInterface", "profile"),
        ("sa.ServiceProfile", "interface_profile"),
    ]
)
class InterfaceProfile(
    ModelIdMixin, DocumentByNameMixin, DocumentByIdMixin, DocumentBiSyncMixin, Document, LabelMixin
):
    """
    Interface SLA profile and settings
    """

    meta = {
        "collection": "interface_profiles",
        "strict": False,
        "auto_create_index": False,
        "indexes": [
            "match_rules.labels",
            "status_discovery",
            ("match_rules.dynamic_order", "match_rules.labels"),
            ("dynamic_classification_policy", "match_rules.labels"),
        ],
    }
    _model_id = "inv.InterfaceProfile"
    enable_setting: ClassVar[str | None] = "enable_interface"
    label_category: ClassVar[str | None] = "interface_profile"
    label_match_ops: ClassVar[set[str] | None] = {"="}
    name = StringField(unique=True, required=True)
    description = StringField()
    style: Style | None = ForeignKeyField(Style, required=False)
    workflow: Workflow = PlainReferenceField(
        Workflow,
        required=True,
        default=partial(Workflow.get_default_workflow, "inv.Interface"),
    )
    # Interface-level events processing
    link_events = StringField(
        required=True,
        choices=[
            ("I", "Ignore Events"),
            ("L", "Log events, do not raise alarms"),
            ("A", "Raise alarms"),
        ],
        default="A",
    )
    # Discovery settings
    discovery_policy = StringField(
        choices=[("I", "Ignore"), ("O", "Create new"), ("R", "Replace"), ("C", "Add to cloud")],
        default="R",
    )
    # Collect mac addresses on interface
    mac_discovery_policy = StringField(
        choices=[
            ("d", "Disabled"),
            ("m", "Management VLAN"),
            ("e", "Transit"),
            ("i", "Direct Downlink"),
            ("c", "Chained Downlink"),
            ("u", "Direct Uplink"),
            ("C", "Cloud Downlink"),
        ],
        default="d",
    )
    # Collect and keep interface status
    status_discovery = StringField(
        choices=[
            ("d", "Disabled"),
            ("e", "Enable"),
            ("c", "Clear Alarm"),
            ("ca", "Clear Alarm if Admin Down"),
            ("rc", "Raise & Clear Alarm"),
        ],
        default="d",
    )
    metric_collected_policy = StringField(
        choices=[
            ("e", "Enable"),
            ("da", "Disable if Admin Down"),
            ("do", "Disable if Oper Down"),
        ],
        default="e",
    )
    allow_lag_mismatch = BooleanField(default=False)
    # Send up/down notifications
    status_change_notification = StringField(
        choices=[
            ("d", "Disabled"),
            ("e", "Enable Message"),
        ],
        default="d",
    )
    default_notification_group: NotificationGroup | None = ForeignKeyField(
        NotificationGroup, required=False
    )
    metrics_default_interval = IntField(default=0, min_value=0)
    # Interface profile metrics
    metrics = EmbeddedDocumentListField(InterfaceProfileMetrics)
    # Alarm weight
    weight = IntField(default=0)
    # User network interface
    # MAC discovery can be restricted to UNI
    is_uni = BooleanField(default=False)
    # Allow automatic segmentation
    allow_autosegmentation = BooleanField(default=False)
    allow_vacuum_bulling = BooleanField(default=False)
    # Validation policy
    interface_validation_policy: InterfaceValidationPolicy | None = PlainReferenceField(
        InterfaceValidationPolicy
    )
    ifdesc_patterns: IfDescPatterns | None = PlainReferenceField(IfDescPatterns)
    ifdesc_handler: Handler | None = PlainReferenceField(Handler)
    # Enable abduct detection on interface
    enable_abduct_detection = BooleanField(default=False)
    subinterface_apply_policy = StringField(
        choices=[
            ("I", "Inherit from Interface"),
            ("R", "By Rule"),
            ("D", "Disable (Interface Only)"),
        ],
        default="D",
    )
    # Capabilities
    caps = EmbeddedDocumentListField(CapsSettings)
    # Dynamic Profile Classification
    dynamic_classification_policy = StringField(
        choices=[("R", "By Rule"), ("D", "Disable")],
        default="R",
    )
    match_rules = EmbeddedDocumentListField(MatchRule)
    # Integration with external NRI and TT systems
    # Reference to remote system object has been imported from
    remote_system: RemoteSystem | None = PlainReferenceField(RemoteSystem)
    # Object id in remote system
    remote_id = StringField()
    # Labels
    labels = ListField(StringField())
    effective_labels = ListField(StringField())

    _default_cache = cachetools.TTLCache(maxsize=100, ttl=60)
    _status_discovery_cache = cachetools.TTLCache(maxsize=10, ttl=120)
    _interface_profile_metrics = cachetools.TTLCache(maxsize=1000, ttl=60)

    DEFAULT_PROFILE_NAME = "default"

    def iter_changed_datastream(self, changed_fields=None) -> Iterator[tuple[str, str]]:
        from .interface import Interface
        from .managedobject import ManagedObject

        if not config.datastream.enable_cfgmetricstarget:
            return
        if (
            changed_fields
            and "metrics_default_interval" not in changed_fields
            and "metrics" not in changed_fields
        ):
            return
        coll = Interface._get_collection()
        mos = [
            row["_id"]
            for row in coll.aggregate(
                [
                    {"$match": {"profile": self.id, "type": {"$in": ["physical", "aggregated"]}}},
                    {"$group": {"_id": "$managed_object"}},
                ]
            )
        ]
        if mos:
            for bi_id in ManagedObject.objects.filter(id__in=mos).values_list("bi_id", flat=True):
                yield "cfgmetricstarget", f"sa.ManagedObject::{bi_id}"

    def __str__(self) -> str:
        return self.name

    @classmethod
    @cachetools.cached(_default_cache, lock=id_lock)
    def get_default_profile(cls) -> Self:
        return InterfaceProfile.objects.filter(name=cls.DEFAULT_PROFILE_NAME).first()

    @classmethod
    @cachetools.cached(_status_discovery_cache, lock=ips_lock)
    def get_with_status_discovery(cls):
        """
        Get list of interface profile ids with status_discovery = True
        """
        return [
            x["_id"]
            for x in InterfaceProfile._get_collection()
            .with_options(read_preference=ReadPreference.SECONDARY_PREFERRED)
            .find({"status_discovery": {"$ne": "d"}}, {"_id": 1})
        ]

    @staticmethod
    def config_from_settings(
        m: InterfaceProfileMetrics, profile_interval: int | None = None
    ) -> MetricConfig:
        """
        Returns MetricConfig from .metrics field
        """
        return MetricConfig(m.metric_type, m.is_stored, m.interval or profile_interval)

    @classmethod
    @cachetools.cached(_interface_profile_metrics, lock=metrics_lock)
    def get_interface_profile_metrics(cls, p_id: ObjectId) -> dict[str, MetricConfig]:
        r = {}
        ipr = InterfaceProfile.get_by_id(p_id)
        if not ipr:
            return r
        for m in ipr.metrics:
            r[m.metric_type.name] = cls.config_from_settings(m, ipr.metrics_default_interval)
        return r

    @property
    def is_enabled_notification(self) -> bool:
        return self.status_change_notification != "d"

    @property
    def allow_subinterface_metrics(self):
        return self.subinterface_apply_policy != "D" and self.metrics

    @property
    def is_default(self) -> bool:
        return self.name == self.DEFAULT_PROFILE_NAME

    def get_caps_config(self) -> dict[str, CapsConfig]:
        """Local Capabilities Config (from Profile)"""
        r = {}
        for c in self.caps:
            r[str(c.capability.id)] = c.get_config()
        return r

    def allow_collected_metric(
        self,
        admin_status: bool | None,
        oper_status: bool | None,
        metric_type: str | None = None,
    ) -> bool:
        """
        Check metric collected policy by interface status
        """
        if self.status_discovery == "d" or self.metric_collected_policy == "e":
            return True
        if metric_type and metric_type in NON_DISABLED_METRIC_TYPE:
            # Not disabled metric
            return True
        if self.metric_collected_policy == "da" and admin_status is False:
            return False
        return not (self.metric_collected_policy == "do" and oper_status is False)

    def get_matcher(self) -> Callable:
        """"""
        expr = [r.get_match_expr() for r in self.match_rules]
        if len(expr) == 1:
            return build_matcher(expr[0])
        return build_matcher({"$or": expr})

    def is_match(self, o) -> bool:
        """Local Match rules"""
        matcher = self.get_matcher()
        ctx = o.get_matcher_ctx()
        return matcher(ctx)

    @classmethod
    def get_profiles_matcher(cls, subinterface: bool = False) -> tuple[tuple[str, Callable], ...]:
        """Build matcher based on Profile Match Rules"""
        r = {}
        if subinterface:
            profiles = InterfaceProfile.objects.filter(subinterface_apply_policy="R")
        else:
            profiles = InterfaceProfile.objects.filter(dynamic_classification_policy__ne="D")
        for ip in profiles:
            for mr in ip.match_rules:
                r[(str(ip.id), mr.dynamic_order)] = build_matcher(mr.get_match_expr())
        return tuple((x[0], r[x]) for x in sorted(r, key=lambda i: i[1]))

    def get_css_class(self) -> str | None:
        return self.style.get_css_class() if self.style else None
