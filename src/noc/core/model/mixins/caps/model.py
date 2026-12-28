# ----------------------------------------------------------------------
# Capabilities mixin for Django models
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

"""
Capabilities support for Django models.

This module imports Django-related types only, never MongoEngine.
"""

# Python modules
import logging
from collections.abc import Iterable, Mapping, Sequence
from typing import Any, Protocol, runtime_checkable

# NOC modules
from noc.core.caps.types import CapsConfig, CapsValue
from noc.core.change.decorator import get_applied_rules, get_datastreams, get_domains
from noc.core.change.model import ChangeField
from noc.core.change.policy import change_tracker
from noc.core.models.inputsources import InputSource

from .base import CapsHost, CapsMixin

caps_logger = logging.getLogger(__name__)


@runtime_checkable
class CapsManager(Protocol):
    """Django manager used to persist caps changes"""

    def filter(self, **kwargs: Any) -> CapsQuerySet: ...


@runtime_checkable
class CapsQuerySet(Protocol):
    """Django queryset used to persist caps changes"""

    def update(self, **kwargs: Any) -> int: ...


@runtime_checkable
class ModelCapsHost(CapsHost, Protocol):
    """
    Protocol for Django-backed objects with caps storage.
    """

    id: int | str | None
    caps: Sequence[Mapping[str, Any]]
    effective_labels: Sequence[str]
    objects: CapsManager

    def get_model_id(self) -> str: ...

    def update_init(self) -> None: ...

    def _reset_caches(self, key: int | str, credential: bool = False) -> None: ...


class ModelCapsMixin(CapsMixin):
    """
    Capabilities support for Django-backed models.

    When inheriting, the mixin must be listed before the NOCModel base
    class so that its capability methods take precedence in the method
    resolution order.

    Example:
        class ManagedObject(ModelBiSyncMixin, ModelCapsMixin, NOCModel):
            name = models.CharField(max_length=64)
    """

    # ty: ignore[incompatible-method-override]  # self narrowed to store host protocol
    def iter_caps(
        self: ModelCapsHost, scope: str | None = None, include_default: bool = False
    ) -> Iterable[CapsValue]:
        """Iterate over model capabilities"""
        # NOC modules
        from noc.models.capability import Capability

        configs = self.get_caps_config()

        for ci in self.caps or []:
            c = Capability.get_by_id(ci["capability"])
            if not c:
                caps_logger.info("Removing unknown capability id %s", ci["capability"])
                continue
            cs = ci.get("scope") or None
            if scope and scope != cs:
                continue
            try:
                source = InputSource(ci.get("source", "manual"))
            except ValueError:
                caps_logger.info(
                    "[%s] Unknown InputSource '%s'. Skipping...", c.name, ci.get("source")
                )
                continue
            value: Any = ci.get("value")
            value = c.clean_value(value)
            yield CapsValue(
                capability=c,
                value=value,
                source=source,
                scope=cs,
                config=configs.pop(str(c.pk), CapsConfig()),
            )
        if not include_default:
            return
        for cid, cfg in configs.items():
            c = Capability.get_by_id(cid)
            if not c:
                continue
            yield CapsValue(
                capability=c,
                value=c.clean_value(cfg.default_value) if cfg.default_value else None,
                source=InputSource.CONFIG,
                config=cfg,
            )

    # ty: ignore[incompatible-method-override]  # self narrowed to store host protocol
    def save_caps(
        self: ModelCapsHost,
        caps: list[CapsValue],
        dry_run: bool = False,
        bulk: Any | None = None,
        changed_fields: list[ChangeField] | None = None,
    ) -> None:
        """Persist capability items to the Django database"""
        prev_labels: set[str] = set()
        caps_labels: set[str] = set()
        new_caps: list[Mapping[str, Any]] = []
        for c in caps:
            new_caps.append(
                {
                    "capability": str(c.capability.pk),
                    "value": c.value,
                    "source": c.source.value,
                    "scope": c.scope or "",
                }
            )
            if c.config.set_label:
                caps_labels |= set(c.get_labels() or ()) | {c.config.set_label}
        for c in self.iter_caps():
            if c.config.set_label and frozenset(c.get_labels() or ()) - caps_labels:
                prev_labels |= set(c.get_labels() or ()) | {c.config.set_label}
        self.caps = new_caps
        if dry_run or not self.id:
            return
        id_ = self.id
        set_op: dict[str, Any] = {"caps": self.caps}
        changed_fields = changed_fields or []
        # Update database include effective labels directly
        # to avoid full save
        if hasattr(self, "effective_labels") and (caps_labels or prev_labels):
            obj_labels = set(self.effective_labels or [])
            if obj_labels and prev_labels:
                obj_labels -= set(prev_labels)
            if caps_labels:
                obj_labels.update(caps_labels)
            changed_fields.append(ChangeField(field="effective_labels", new=sorted(obj_labels)))
            set_op["effective_labels"] = sorted(obj_labels)
        # Register changes
        change_tracker.register(
            "update",
            self.get_model_id(),
            str(id_),
            fields=changed_fields,
            audit=True,
            datastreams=get_datastreams(self),
            domains=get_domains(self, changed_fields),
            reactions_rules=get_applied_rules(self, "update", changed_fields=changed_fields),
            caps=[cf.field for cf in changed_fields or []],
        )
        self.objects.filter(id=id_).update(**set_op)
        self.update_init()
        self._reset_caches(id_, credential=True)
