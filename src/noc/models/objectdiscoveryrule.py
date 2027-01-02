# ---------------------------------------------------------------------
# ObjectDiscovery Rule model
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Future imports

# Python modules
import operator
from functools import partial
from itertools import filterfalse
from threading import Lock
from typing import Any, cast

# Third-party modules
import cachetools
from mongoengine.document import Document
from mongoengine.fields import (
    BooleanField,
    EmbeddedDocumentListField,
    IntField,
    StringField,
    UUIDField,
)

# NOC modules
from noc.core.change.decorator import change
from noc.core.collection.config import CollectionConfig
from noc.core.ip import IP, IPv4
from noc.core.model.decorator import on_delete_check, on_save
from noc.core.model.mixins.by_id.document import DocumentByIdMixin
from noc.core.model.mixins.collection import CollectionMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.mongo.fields import PlainReferenceField
from noc.core.prettyjson import to_json
from noc.core.purgatorium import ETL_SOURCE

from .label import Label
from .modeltemplate import ModelTemplate
from .partials.matchcheck import MatchCheck  # noqa: F401
from .partials.matchdata import MatchData  # noqa: F401
from .partials.matchitem import MatchItem  # noqa: F401
from .partials.networkrange import NetworkRange  # noqa: F401
from .partials.objectdiscoveryrule_checkitem import CheckItem  # noqa: F401
from .partials.sourceitem import SourceItem  # noqa: F401
from .pool import Pool
from .remotesystem import RemoteSystem
from .workflow import Workflow

id_lock = Lock()
rules_lock = Lock()


@change
@on_save
@on_delete_check(check=[("sa.DiscoveredObject", "rule")])
class ObjectDiscoveryRule(ModelIdMixin, DocumentByIdMixin, CollectionMixin, Document):
    meta = {
        "collection": "objectdiscoveryrules",
        "strict": False,
        "auto_create_index": False,
    }
    _model_id = "sa.ObjectDiscoveryRule"

    _json_collection = CollectionConfig(
        name="sa.objectdiscoveryrules",
        unique_fields=["name"],
    )

    name = StringField(unique=True, required=True)
    description = StringField()
    is_active = BooleanField(default=True)
    # Global ID
    uuid = UUIDField(binary=True)
    # Rule preference, processed from lesser to greater
    preference = IntField(required=True, default=100)
    network_ranges = EmbeddedDocumentListField(NetworkRange)
    workflow: Workflow = PlainReferenceField(
        Workflow, default=partial(Workflow.get_default_workflow, "sa.DiscoveredObject")
    )
    sources = EmbeddedDocumentListField(SourceItem)  # Source match and priority
    # deduplicate_fields =
    conditions = EmbeddedDocumentListField(MatchItem)
    update_interval = IntField(default=0)
    expired_ttl = IntField(default=0)  # Time for expired source
    enable_ip_scan_discovery = BooleanField(default=False)
    ip_scan_discovery_interval = IntField(default=3600)
    checks = EmbeddedDocumentListField(CheckItem)
    #
    # actions= EmbeddedDocumentListField(MetricActionItem)
    # log - add record as new
    # approve - send approve
    # ignore - ignore state
    # UnApprove, manual approve ?
    # duplicate state
    # notification_group
    # notification_template =
    default_action = StringField(
        choices=[
            ("new", "As New"),  # Set Rule, Save Record as New
            ("approve", "Approve"),  # Set Rule, Approve Record
            # ("remove", "Remove"),  # Set Rule and Send Ignored Signal
            ("ignore", "Ignore"),  # Ignore Record
            ("skip", "Skip"),  # SkipRule, if Rule Needed for Discovery Settings
            ("log", "Log"),  # Log that rule match
        ],
        default="new",
    )
    # stop_processed = BooleanField(default=False)
    sync_approved = BooleanField(default=False)  # sync record on
    default_template: ModelTemplate | None = PlainReferenceField(ModelTemplate)

    _prefix_cache = cachetools.TTLCache(maxsize=10, ttl=600)
    _rules_cache = cachetools.TTLCache(10, ttl=90)

    def __str__(self) -> str:
        return self.name

    @property
    def required_sources(self) -> frozenset[str]:
        """Return required sources for rule"""
        return frozenset(s.source for s in self.sources if s.is_required)

    @property
    def required_systems(self) -> frozenset[str]:
        """Return required RemoteSystems for rule"""
        return frozenset(
            str(s.remote_system.id) for s in self.sources if s.is_required and s.remote_system
        )

    @classmethod
    @cachetools.cached(_rules_cache, lock=rules_lock)
    def get_rules_by_source(cls, sources: frozenset[str] | None = None):
        """
        Return list rules match Instance for sources
        Args:
            sources:
        """
        r = []
        for rule in ObjectDiscoveryRule.objects.filter(
            is_active=True, default_action__ne="skip"
        ).order_by("preference"):
            if sources and rule.required_sources and (rule.required_sources - sources):
                continue
            r.append(rule)
        return r

    @classmethod
    def get_effective_data(
        cls, sources: list[str], data: list[Any]
    ) -> tuple[dict[str, str], set[str], set[str]]:
        """
        Merge data by Source Priority
        Args:
            sources: List sources getting data
            data: Effective data on source
        """
        r = {}
        labels, groups = set(), set()
        for di in sorted(
            filterfalse(lambda d: d.source not in sources, data),
            key=lambda x: sources.index(x.source),
        ):
            for key, value in di.data.items():
                if key in r or not value:
                    continue
                r[key] = value
            if di.labels:
                labels |= set(Label.merge_labels([di.labels], add_wildcard=True))
            if di.service_groups:
                groups |= set(di.service_groups)
        return r, labels, groups

    def merge_sources(self, sources: list[str]) -> list[str]:
        """Merge based source and Rules source ->"""
        if not self.sources:
            return sources
        rs = [s.source for s in self.sources]
        return sorted(
            set(rs).intersection(set(sources)), key=lambda x: rs.index(x) if x in rs else 999
        )

    @classmethod
    def get_rule(
        cls,
        address,
        pool: Pool,
        checks: list[Any],
        data: list[Any] | None = None,
        sources: list[str] | None = None,
    ) -> ObjectDiscoveryRule | None:
        """
        Return Effective rule by discovered data

        Args:
            address: IP Address for record
            pool: IP Address Pool
            checks: Check Result Status
            data: Effective data dict: DataItem
            sources: List sources for record

        """
        ss = frozenset(sources)
        for rule in ObjectDiscoveryRule.get_rules_by_source(ss):
            if ETL_SOURCE in ss and rule.required_systems - {
                str(d.remote_system.id) for d in data if d.remote_system and not d.is_delete
            }:
                continue
            r_data, r_labels, r_groups = cls.get_effective_data(
                [s.source for s in rule.sources] or sources, data
            )
            if rule.is_match(address, pool, checks, r_labels, r_data, r_groups):
                return rule

    def on_save(self) -> None:
        """
        Refresh records after update rule
        """
        from .discoveredobject import DiscoveredObject

        changed_fields = frozenset(getattr(self, "_changed_fields", None) or [])
        if not changed_fields or changed_fields.intersection(
            ["sources", "default_action", "sync_approved"]
        ):
            # Set record on rule is_dirty
            DiscoveredObject.objects.filter(rule=self.id).update(is_dirty=True)

    @property
    def json_data(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "$collection": self._json_collection.name,
            "uuid": self.uuid,
            "is_active": self.is_active,
            "description": self.description,
            "preference": self.preference,
            "workflow__uuid": str(self.workflow.uuid),
            "network_ranges": [c.json_data for c in self.network_ranges],
            "checks": [c.json_data for c in self.checks],
            "sources": [c.json_data for c in self.sources],
            "conditions": [c.json_data for c in self.conditions],
            "enable_ip_scan_discovery": self.enable_ip_scan_discovery,
            "ip_scan_discovery_interval": self.ip_scan_discovery_interval,
            "default_action": self.default_action,
        }

    def to_json(self) -> str:
        return to_json(
            self.json_data,
            order=[
                "name",
                "$collection",
                "uuid",
                "description",
            ],
        )

    @staticmethod
    def parse_check(checks: list[Any]) -> dict[tuple[str, int], bool]:
        """
        Parse Check Result list to Dict

        Args:
            checks: - List of Check Result

        """
        all_checks: set[str] = set()
        check_r: dict[tuple[str, int], bool] = {}
        for c in checks:
            if not c.skipped:
                all_checks.add(c.name)
                check_r[(c.name, c.port)] = c.status
                check_r[(c.name, 0)] = c.status
        return check_r

    def is_match(
        self,
        address: str,
        pool: Pool,
        checks: list[Any],
        labels: list[str],
        data: dict[str, Any],
        groups: list[str],
    ) -> bool:
        """
        Check discovered record for match rule

        Args:
            address: IP Address
            pool: Discovered pool
            checks: List Result of Protocol Checks
            labels: Labels list
            data: Effective data
            groups: record groups
        """
        address = IP.prefix(address)
        if self.network_ranges:
            if not any(p for p in self.get_prefixes(pool) if address in p):
                return False
        if not self.conditions:
            return True
        checks = self.parse_check(checks)
        return any(c.is_match(labels, data, checks, groups) for c in self.conditions)

    @cachetools.cachedmethod(operator.attrgetter("_prefix_cache"), lock=lambda _: id_lock)
    def get_prefixes(self, pool: Pool | None = None) -> list[IPv4]:
        """Return configured prefixes"""
        r = []
        for net in self.network_ranges:
            if net.exclude or (pool and pool != net.pool):
                continue
            prefix, *range = net.network.split("-")
            if not range:
                r.append(cast("IPv4", IPv4.prefix(prefix)))
            elif len(range) == 1:
                r += IPv4.range_to_prefixes(prefix, range[0])
            else:
                # Unknown format
                continue
        return r

    def get_pool(self, address: str) -> Pool | None:
        """
        Return pool for address
        Args:
            address: IP Address for check
        """
        address = IP.prefix(address)
        for net in self.network_ranges:
            prefix = IP.prefix(net.network)
            if address in prefix:
                return net.pool
        return None

    def get_action(
        self,
        checks: list[Any],
        labels: list[str] | None = None,
        data: dict[str, Any] | None = None,
        groups: list[str] | None = None,
    ) -> str:
        """
        Return Discovered object action
        Args:
            checks: Discovered object checks result
            labels: Labels list
            data: Collected effective data
            groups: Groups
        """
        checks = self.parse_check(checks)
        action: str | None = None
        for c in self.conditions:
            if c.is_match(labels, data, checks, groups or set()) and c.action:
                action = c.action
        return action or str(self.default_action)

    def get_sync_settings(
        self,
        source,
        remote_system: RemoteSystem | None = None,
    ) -> SourceItem | None:
        """Get synced Setting for source"""
        r = None
        for s in self.sources:
            if s.source != source:
                continue
            if not remote_system and source != "etl":
                r = s
                break
            if s.remote_system == remote_system:
                r = s
                break
            if not s.remote_system:
                r = s
        return r
