# ----------------------------------------------------------------------
# Explicit model_id attribute validation
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

"""
Stage 2.1 validation: every concrete model declares _model_id.

Class-introspection checks (no DB data required):

- every concrete model (Django models from the app registry,
  mongoengine documents from the Document subclass walk) is a
  ModelIdMixin subclass and get_model_id() works;
- model ids are globally unique;
- for Django models the app part of the id equals Meta.app_label;
- for every _MODELS registry key, get_model(key).model_id == key;
- the legacy noc.models.get_model_id() agrees with the new attribute
  for every class whose registry path is its defining module (the two
  stale re-export indirections, inv.SensorProfile and pm.AgentProfile,
  are pinned separately and fixed in Stage 1).
"""

# Python modules
import importlib
from pathlib import Path
from typing import cast

# Third-party modules
from django.apps import apps
from mongoengine.document import Document

# NOC modules
import noc
from noc.core.model.base import NOCModel
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.models import _MODELS, get_model
from noc.models import get_model_id as legacy_get_model_id
from noc.settings import INSTALLED_APPS


def _import_model_modules() -> None:
    """Import every model module.

    The _MODELS registry resolves lazily and a few concrete models are
    not registered at all, so the model modules of every installed app
    are imported from the filesystem. To be replaced by the flat
    noc.models package walk in Step 2.3.
    """
    noc_root = Path(noc.__file__).parent
    for app in INSTALLED_APPS:
        app_dir = noc_root / app.rsplit(".", 1)[1] / "models"
        if not app_dir.is_dir():
            continue
        for module in sorted(app_dir.glob("*.py")):
            if module.name != "__init__.py":
                importlib.import_module(f"{app}.models.{module.stem}")
    spike_dir = noc_root / "models_spike"
    if spike_dir.is_dir():
        for module in sorted(spike_dir.glob("*.py")):
            if module.name != "__init__.py":
                importlib.import_module(f"noc.models_spike.{module.stem}")


def _mongo_documents() -> list[type]:
    """Return every concrete mongoengine Document subclass."""
    result: list[type] = []
    pending: list[type] = [Document]
    seen: set[type] = {Document}
    while pending:
        cls = pending.pop()
        for sub in cls.__subclasses__():
            if sub in seen:
                continue
            seen.add(sub)
            if not cast("type[Document]", sub)._meta.get("abstract", False):
                result.append(sub)
            pending.append(sub)
    return result


def _concrete_classes() -> dict[type, str]:
    """Return {class: "django" | "mongo"} for every concrete model class."""
    result: dict[type, str] = {}
    for cls in apps.get_models():
        result[cls] = "django"
    for sub in _mongo_documents():
        result[sub] = "mongo"
    return result


def test_model_id_present_and_unique(database):
    """Every concrete model declares _model_id; ids are unique."""
    # Force-import every model module (the registry resolves lazily;
    # the Document subclass walk only sees imported modules)
    _import_model_modules()

    concrete = _concrete_classes()
    assert len(concrete) >= 250

    ids: dict[str, type] = {}
    for cls, kind in concrete.items():
        model_cls = cast("type[ModelIdMixin]", cls)
        assert issubclass(cls, ModelIdMixin), cls
        model_id = model_cls.get_model_id()
        assert model_id, cls
        assert model_id not in ids, f"duplicate id {model_id}: {ids[model_id]} / {cls}"
        ids[model_id] = cls
        if kind == "django":
            assert model_id.split(".")[0] == cast("type[NOCModel]", cls)._meta.app_label, (
                cls,
                model_id,
            )


def test_model_id_matches_registry(database):
    """For every _MODELS key, get_model(key).model_id == key."""
    for model_id, path in _MODELS.items():
        model_cls = cast("type[ModelIdMixin]", get_model(model_id))
        assert model_cls.get_model_id() == model_id, (model_id, path, model_cls.get_model_id())


def test_model_id_legacy_convergence(database):
    """Legacy get_model_id agrees with the new attribute where it works."""
    diverged: list[str] = []
    for model_id, path in _MODELS.items():
        cls = get_model(model_id)
        registry_module, _ = path.rsplit(".", 1)
        if registry_module == cls.__module__:
            try:
                legacy = legacy_get_model_id(cls)
            except AttributeError:
                diverged.append(f"{model_id}: legacy AttributeError")
                continue
            if legacy != cast("type[ModelIdMixin]", cls).get_model_id():
                diverged.append(f"{model_id}: legacy {legacy} != new")
    assert not diverged, diverged

    # Pinned stale re-export indirections: the registry module differs
    # from the defining module, so the legacy module-based fallback is
    # what keeps them correct today (Stage 1 re-points the registry
    # values to the defining module)
    for model_id in ("inv.SensorProfile", "pm.AgentProfile"):
        cls = get_model(model_id)
        registry_module, _ = _MODELS[model_id].rsplit(".", 1)
        assert registry_module != cls.__module__, model_id
        assert legacy_get_model_id(cls) == model_id, model_id
