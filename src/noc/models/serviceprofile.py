# ----------------------------------------------------------------------
# Service Profile
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Future imports

# Python modules
from collections import defaultdict
from collections.abc import Iterable
from functools import partial
from threading import Lock

# Third-party modules
import cachetools
from mongoengine.document import Document
from mongoengine.fields import (
    BooleanField,
    EmbeddedDocumentListField,
    IntField,
    ListField,
    ReferenceField,
    StringField,
)
from mongoengine.queryset.visitor import Q as m_q
from pymongo import UpdateOne

# NOC modules
from noc.core.caps.types import CapsConfig
from noc.core.change.decorator import change
from noc.core.defer import defer
from noc.core.diagnostic.types import DiagnosticConfig
from noc.core.hash import hash_int
from noc.core.model.decorator import on_delete_check, on_save
from noc.core.model.mixins.bi.document import DocumentBiSyncMixin
from noc.core.model.mixins.by_code.document import DocumentByCodeMixin
from noc.core.model.mixins.by_id.document import DocumentByIdMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.mongo.fields import PlainReferenceField
from noc.models.partials.alarmstatusrule import AlarmStatusRule  # noqa: F401
from noc.models.partials.calculatedstatusrule import CalculatedStatusRule  # noqa: F401
from noc.models.partials.diagnosticsettings import DiagnosticSettings  # noqa: F401
from noc.models.partials.instancesettings import InstanceSettings  # noqa: F401
from noc.models.types.serviceinstanceconfig import (
    InstanceType,
    ServiceInstanceConfig,
    ServiceInstanceTypeConfig,
)
from noc.models.types.serviceprofile_consts import condition_map  # noqa: F401
from noc.models.types.servicestatus import Status

from .alarmclass import AlarmClass
from .alarmseverity import AlarmSeverity
from .capsprofile import CapsProfile
from .interfaceprofile import InterfaceProfile
from .label import Label
from .remotesystem import RemoteSystem
from .workflow import Workflow

id_lock = Lock()


# def get_status(
#     self, severities: List[int], max_services: Optional[int] = None
# ) -> Optional[AlarmSeverity]:
#     severity = 0
#     if self.transfer_function == "max":
#         severity = max(severities)
#     elif self.transfer_function == "min":
#         severity = min(severities)
#     elif self.transfer_function == "percent" and self.percent:
#         c = Counter(sorted(severities, reverse=True))
#         r = 0
#         r_max = max_services or sum(c.values())
#         for s, count in c.items():
#             r += count
#             if (r / r_max) * 100 >= self.percent:
#                 if not self.severity:
#                     severity = s
#                     break
#                 if self.severity and AlarmSeverity.get_severity(s) >= self.severity:
#                     severity = s
#                     break
#     if not severity:
#         return None
#     return self.status


@Label.match_labels("serviceprofile", allowed_op={"="})
@Label.model
@change
@on_save
@on_delete_check(
    check=[("sa.Service", "profile")],
    clean_lazy_labels="serviceprofile",
)
class ServiceProfile(
    ModelIdMixin, DocumentByCodeMixin, DocumentByIdMixin, DocumentBiSyncMixin, Document
):
    """
    Attributes:
        status_transfer_policy: Configure Transfer status to dependencies
            * D - Disable Status Transfer
            * T - Transfer received status, without changes
            * S - transfer self Status
    """

    meta = {
        "collection": "serviceprofiles",
        "strict": False,
        "auto_create_index": False,
        "indexes": ["labels"],
    }
    _model_id = "sa.ServiceProfile"
    name = StringField(unique=True, required=True)
    description = StringField()
    # Jinja2 service label template
    card_title_template = StringField()
    # Short service code for reporting
    code = StringField()
    # FontAwesome glyph
    glyph = StringField()
    # Glyph order in summary
    display_order = IntField(default=100)
    # Show in total summary
    show_in_summary = BooleanField(default=True)
    workflow: Workflow = PlainReferenceField(
        Workflow, default=partial(Workflow.get_default_workflow, "sa.ServiceProfile")
    )
    # Auto-assign interface profile when service binds to interface
    interface_profile: InterfaceProfile = ReferenceField(InterfaceProfile)
    # Alarm weight
    weight: int = IntField(default=0)
    # Status Policies
    status_transfer_policy = StringField(
        choices=[
            ("D", "Disable"),
            ("T", "Transparent"),
            ("S", "Self"),
        ],
        default="S",
    )
    # From Parent
    parent_status_policy = StringField(
        choices=[
            ("D", "Disable"),
            ("T", "Transparent"),
            ("R", "By Rule"),
        ],
        default="T",
    )
    calculate_status_function = StringField(
        choices=[
            ("D", "Disable"),
            ("MX", "Max status"),
            ("MN", "Min status"),
            ("R", "By Rule"),
        ],
        default="MX",
    )
    calculate_status_rules = EmbeddedDocumentListField(CalculatedStatusRule)
    # Alarm Binding
    alarm_affected_policy = StringField(
        choices=[
            ("D", "Disable"),
            ("B", "By Reference"),
            ("A", "By Instance"),
            ("O", "Only Filter"),
        ],
        default="D",
    )
    alarm_status_rules = EmbeddedDocumentListField(AlarmStatusRule)
    raise_status_alarm_policy = StringField(
        choices=[
            ("D", "Disable"),
            ("G", "Group"),
            ("R", "Root Group"),
            ("A", "Direct"),
        ],
        default="R",
    )
    alarm_subject_template: str | None = StringField(required=False)
    raise_alarm_class = ReferenceField(AlarmClass)
    include_root_group = BooleanField(default=False)
    # Instance Resources
    # Default Config
    instance_policy = StringField(
        choices=[
            ("D", "Disable"),  # Disabled
            ("A", "Any"),
            ("C", "From Config"),  # By Settings
            # ("G", "By Group"),  # By Settings
            # ("N", "Resource Binding"),
            # ("O", "Allow Register"),
        ],
        default="A",
    )
    instance_settings = EmbeddedDocumentListField(InstanceSettings, required=False)
    # Send up/down notifications
    status_change_notification = StringField(
        choices=[
            ("d", "Disabled"),
            ("e", "Enable Message"),
        ],
        default="d",
    )
    # Diagnostics status
    diagnostic_status = EmbeddedDocumentListField(DiagnosticSettings)
    # Capabilities
    caps_profile: CapsProfile | None = ReferenceField(CapsProfile, required=False)
    caps_exposed: bool = BooleanField(default=False)
    # Integration with external NRI and TT systems
    # Reference to remote system object has been imported from
    remote_system = ReferenceField(RemoteSystem)
    # Object id in remote system
    remote_id = StringField()
    # Labels
    labels = ListField(StringField())

    _alarm_rule_cache = cachetools.TTLCache(50, ttl=120)

    DEFAULT_PROFILE_NAME = "default"
    DEFAULT_WORKFLOW_NAME = "Service Default"

    def __str__(self):
        return self.name

    def on_save(self) -> None:
        cf = frozenset(getattr(self, "_changed_fields", []))
        if not hasattr(self, "_changed_fields") or "interface_profile" in self._changed_fields:
            defer(
                "noc.models.serviceprofile.refresh_interface_profiles",
                key=hash_int(self.id),
                sp_id=str(self.id),
                ip_id=str(self.interface_profile.id) if self.interface_profile else None,
            )
        if (not hasattr(self, "_changed_fields") and self.caps_exposed) or cf.intersection(
            {"caps_profile", "caps_exposed"}
        ):
            defer(
                "noc.models.service.refresh_exposed_caps",
                key=hash_int(self.id),
                svc_profile_ids=[str(self.id)],
            )

    @classmethod
    def can_set_label(cls, label):
        return Label.get_effective_setting(label, "enable_serviceprofile")

    @classmethod
    def iter_lazy_labels(cls, service_profile: ServiceProfile):
        yield f"noc::serviceprofile::{service_profile.name}::="

    @classmethod
    def get_status_by_severity(cls, severity: int) -> Status:
        """Calculate Status by Alarm Severity"""
        for num, s in enumerate(AlarmSeverity.objects.filter().order_by("-severity")):
            if num > 3:
                break
            status = Status(4 - num)
            if s.severity <= severity and status >= Status.SLIGHTLY_DEGRADED:
                return status
        return Status.UNKNOWN

    def get_caps_config(self) -> dict[str, CapsConfig]:
        """Local Capabilities Config (from Profile)"""
        r = {}
        if not self.caps_profile:
            return r
        if self.caps_exposed:
            exposed_models = ["sa.ManagedObject"]
        else:
            exposed_models = None
        for c in self.caps_profile.caps:
            r[str(c.capability.id)] = c.get_config(exposed_models=exposed_models)
        return r

    def get_instance_config(
        self, i_type: InstanceType, name: str | None = None
    ) -> ServiceInstanceTypeConfig | None:
        """Getting instance Config"""
        if self.instance_policy == "A":
            cfg = ServiceInstanceTypeConfig()
        else:
            cfg = None
        # Check policy
        for s in self.instance_settings:
            if s.instance_type != i_type:
                continue
            if name and name.endswith("@") and not s.name:
                cfg = s.get_config()
                break
            if name and s.name and name.endswith(s.name):
                cfg = s.get_config()
                break
            if not name and not s.name:
                cfg = s.get_config()
        return cfg

    @property
    def is_enabled_notification(self) -> bool:
        return self.status_change_notification != "d"

    def get_resource_policy(self, type: str = "service") -> None:
        """
        Return resource binding policy
        Attrs:
            type: service, client
        """

    def get_rule_by_alarm(self, aa, is_reference: bool = False) -> AlarmStatusRule | None:
        if self.alarm_affected_policy == "D":
            return None
        if self.alarm_affected_policy == "B" and not self.alarm_status_rules:
            return AlarmStatusRule(affected_instance=False)
        for r in self.alarm_status_rules:
            if r.is_match(aa, is_reference=is_reference):
                return r
        # if self.alarm_affected_policy == "B" or self.alarm_affected_policy == "I":
        #    return AlarmStatusRule(affected_instance=True)
        return None

    def calculate_alarm_status(self, aa) -> Status:
        """
        Calculate Alarm status by rule
        Attrs:
            aa: Active Alarm Instance
        """
        if not self.alarm_status_rules:
            return self.get_status_by_severity(aa.severity)
        for r in self.alarm_status_rules:
            if not r.is_match(aa):
                continue
            if r.status:
                return r.status
            return self.get_status_by_severity(aa.severity)
        return Status.UNKNOWN

    @classmethod
    @cachetools.cached(_alarm_rule_cache, lock=id_lock)
    def get_alarm_rules(cls) -> list[tuple[str, tuple[AlarmStatusRule, ...] | None, str]]:
        """
        Getting rules by policy
          * D - Not processed
          * B - For alarms on service component
          * A - Match Service Instance
          * O - Only Rules
        """
        r = []
        for p in ServiceProfile.objects.filter(alarm_affected_policy__ne="D"):
            if p.alarm_affected_policy == "O" and not p.alarm_status_rules:
                # Not settings
                continue
            if not p.alarm_status_rules:
                r.append((p.id, None, p.alarm_affected_policy))
            else:
                r.append((p.id, tuple(p.alarm_status_rules), p.alarm_affected_policy))
        return r

    @classmethod
    def get_alarm_service_filter(cls, alarm) -> list[tuple[m_q | None, list[str]]]:
        """Getting alarm filter by ServiceProfile rules"""
        from .serviceinstance import ServiceInstance

        r = defaultdict(list)
        queries: dict[str, m_q | None] = {}
        for pid, rules, policy in ServiceProfile.get_alarm_rules():
            if rules is None and policy == "A":
                q = ServiceInstance.get_instance_filter_by_alarm(
                    alarm,
                    include_object=True,
                )
                if q:
                    queries[str(q)] = q
                    r[str(q)].append(pid)
            if not rules or policy == "B":
                continue
            q = m_q()
            for rule in rules:
                if not rule.is_match(alarm):
                    continue
                if rule.affected_instance:
                    q |= ServiceInstance.get_instance_filter_by_alarm(alarm, include_object=True)
                else:
                    # Without instance rule
                    r[None].append(pid)
            if q:
                queries[str(q)] = q
                r[str(q)].append(pid)
        return [(queries[x] if x else x, r[x]) for x in r]

    @classmethod
    def _reset_caches(cls, id) -> None:
        cls.invalidate_id_cache(id)

    def iter_configured_instances(self) -> Iterable[ServiceInstanceConfig]:
        """Get configuration"""
        for settings in self.instance_settings:
            yield settings.get_instance_type()

    def iter_diagnostic_configs(self, svc) -> Iterable[DiagnosticConfig]:
        """Iterate over configured diagnostic"""
        for s in self.diagnostic_status or []:
            yield s.get_config()


def refresh_interface_profiles(sp_id, ip_id) -> None:
    from .interface import Interface
    from .service import Service

    svc = [x["_id"] for x in Service._get_collection().find({"profile": sp_id}, {"_id": 1})]
    if not svc:
        return
    collection = Interface._get_collection()
    bulk = []
    bulk.append(UpdateOne({"_id": {"$in": svc}}, {"$set": {"profile": ip_id}}))
    collection.bulk_write(bulk, ordered=False)
