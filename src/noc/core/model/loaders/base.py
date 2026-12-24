# ----------------------------------------------------------------------
# Model registry loaders
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------
"""
Model registry loaders.

ModelLoader
    Gufo Loader for the flat model package: one module, exactly
    one model. A module defining more than one model raises
    ``RuntimeError``.

FeatureModelLoader
    ModelLoader filtered by a feature mixin: only models
    inheriting the given mixin are yielded.
"""

# Python modules
from collections.abc import Iterable
from types import ModuleType
from typing import Any

# Third-party modules
from django.db.models import Model as DjangoModel
from gufo.loader import Loader
from mongoengine.document import Document


class ModelLoader(Loader[type[DjangoModel | Document]]):
    """
    Flat model loader.

    Each scanned module must define exactly one model (a subclass
    of ``django.db.models.Model`` or ``mongoengine.document.
    Document``); a module defining several models raises
    ``RuntimeError``.
    """

    def iter_members(self, module: ModuleType) -> Iterable[tuple[str, object]]:
        """
        Guard: exactly one own model per module.

        Args:
            module: Module to inspect.

        Returns:
            Tuples with member names and objects.

        Raises:
            RuntimeError: If the module defines multiple models.
        """
        members = list(super().iter_members(module))
        is_valid = self._get_validator()
        own = [
            m
            for _n, m in members
            if is_valid(m) and getattr(m, "__module__", None) == module.__name__
        ]
        if len(own) > 1:
            names = sorted(getattr(m, "__name__", "?") for m in own)
            msg = f"Module {module.__name__} defines multiple models: {names}"
            raise RuntimeError(msg)
        return members


class FeatureModelLoader(ModelLoader):
    """
    ModelLoader filtered by a feature mixin.

    Only models inheriting the ``feature`` mixin are yielded; the
    one-model-per-module guard still applies.
    """

    def __init__(self, feature: type, **kwargs: Any) -> None:
        super().__init__(**kwargs)
        self._feature = feature

    def iter_members(self, module: ModuleType) -> Iterable[tuple[str, object]]:
        """
        Yield only the feature models of the module.

        Args:
            module: Module to inspect.

        Returns:
            Tuples with member names and feature models.
        """
        for name, member in super().iter_members(module):
            if isinstance(member, type) and issubclass(member, self._feature):
                yield name, member
