# ----------------------------------------------------------------------
# Spike: a Django model outside its app's models/ package
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

"""
Spike test: the `project` app (1 model) micro-migrated to a shared package.

The model file now lives at ``noc/models_spike/project.py`` (a stand-in for
the future flat ``noc.models`` package), the ``noc/project/models/`` package
is removed, and ``_MODELS`` plus all importers point to the new path.
See var/flatten-models.md, step 2.0.

Django 4.2 facts verified here:

- ``AppConfig.import_models()`` hardcodes ``<name>.models`` and ignores the
  ``models_module`` attribute, so an app without a ``models/`` directory is
  an ordinary app whose ``import_models()`` is a no-op;
- model classes register per ``Meta.app_label`` via the ``NOCModelBase``
  metaclass, independent of module location.

Verifies: the project registry, per-label registration of every Django
model from ``_MODELS``, FK resolution across apps, system checks and ORM.
"""

# Python modules
import importlib

# Third-party modules
from django.apps import apps
from django.core import checks

# NOC modules
from noc.core.model.base import NOCModel
from noc.models import _MODELS, is_document
from noc.models_spike.project import Project
from noc.peer.models.asn import AS


def test_spike_project_model_migrated(database):
    """Project model from a shared package: registration, checks, ORM."""
    # The project app no longer has a models module
    assert apps.app_configs["project"].models_module is None

    # Project registers under its own app_label from the shared package
    assert Project._meta.app_label == "project"
    assert Project._meta.app_config.label == "project"
    assert Project in apps.app_configs["project"].get_models()

    # All Django models from the registry: registered under own app_label
    django_models: list[type[NOCModel]] = []
    for path in _MODELS.values():
        module_name, class_name = path.rsplit(".", 1)
        cls = getattr(importlib.import_module(module_name), class_name)
        if not is_document(cls):
            django_models.append(cls)
    assert django_models, "no django models found in _MODELS"
    for cls in django_models:
        label = cls._meta.app_label
        assert cls._meta.app_config.label == label, cls.__name__
        assert cls in apps.app_configs[label].get_models(), cls.__name__

    # FK from another app's model to Project still resolves
    assert AS._meta.get_field("project").related_model is Project

    # Model checks on the moved model and an FK consumer: no errors.
    # (A full checks.run_checks() is out of scope: it trips over a
    # pre-existing int/str max_length bug in an unrelated model.)
    for model in (Project, AS):
        errors = [e for e in model.check() if e.level >= checks.ERROR]
        assert not errors, (model.__name__, errors)

    # ORM smoke (migrated PostgreSQL from the database fixture)
    Project.objects.count()
    assert Project.objects.filter(pk=None).count() == 0
