# ----------------------------------------------------------------------
# Model id mixin: explicit persistent model identity
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

"""
Explicit persistent model identity.

ModelIdMixin
    Store-agnostic mixin exposing the persistent model id declared
    by each concrete model in the ``_model_id`` class attribute.

This module must not import store-specific ORMs (Django or MongoEngine);
the identity is a plain class attribute, so a single base class serves
both stores.
"""

# Python modules
from typing import ClassVar


class ModelIdMixin:
    """
    Explicit persistent model identity.

    Every concrete model declares its persistent id in the
    ``_model_id`` class attribute. The id is stable across module
    relocations and is the key for persistent artifacts (change log,
    reaction rules, dynamic profiles).

    When inheriting, the mixin must be listed before the model base
    class (NOCModel or Document) so that its method takes precedence
    in the method resolution order.

    Methods contributed to the class:
        get_model_id: Return the persistent model id

    Example:
        class Project(ModelIdMixin, NOCModel):
            _model_id = "project.Project"
    """

    _model_id: ClassVar[str]

    @classmethod
    def get_model_id(cls) -> str:
        """
        Return the persistent model id.

        Returns:
            Model id in the "app.Model" form, declared by the class.

        Raises:
            AttributeError: if the class does not declare _model_id.
        """
        return cls._model_id
