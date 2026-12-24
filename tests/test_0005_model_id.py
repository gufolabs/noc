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
- for every registry model id, get_model(id).get_model_id() == id;
- the two former re-export indirections (inv.SensorProfile and
  pm.AgentProfile) resolve to their defining modules.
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
from noc.models import get_model, iter_model_id


def _import_model_modules() -> None:
    """Import every model module.

    The registry resolves lazily, so every module of the flat
    noc.models package is imported from the filesystem. The ch/
    subpackage (ClickHouse models, a different ORM, no _model_id)
    is out of scope; the former noc.bi.models dashboard documents
    now live at the package top level and are covered by the scan.
    """
    noc_root = Path(noc.__file__).parent
    for module in sorted((noc_root / "models").glob("*.py")):
        if module.name != "__init__.py":
            importlib.import_module(f"noc.models.{module.stem}")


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


def test_model_id_matches_registry(database) -> None:
    """For every registry model id, get_model(id).get_model_id() == id."""
    for model_id in iter_model_id():
        model_cls = cast("type[ModelIdMixin]", get_model(model_id))
        assert model_cls.get_model_id() == model_id, model_id


def test_profile_models_resolve_own_module(database) -> None:
    """The former re-export indirections resolve to defining modules."""
    for model_id, module in (
        ("inv.SensorProfile", "noc.models.sensorprofile"),
        ("pm.AgentProfile", "noc.models.agentprofile"),
    ):
        cls = get_model(model_id)
        assert cls.__module__ == module, (model_id, cls.__module__)
