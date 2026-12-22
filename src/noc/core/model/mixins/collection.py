# ----------------------------------------------------------------------
# Collection mixin: JSON export contract for collection synchronization
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

"""
Collection synchronization contract.

CollectionMixin
    Store-agnostic mixin declaring that a model implements the
    JSON collection contract: the ``_json_collection``
    configuration, the ``to_json()`` content serializer and the
    ``get_json_path()`` file path.

This module must not import store-specific ORMs (Django or
MongoEngine); the contract is a plain pair of methods and a class
attribute, so a single base class serves both stores.
"""

# Python modules
from pathlib import Path
from typing import TYPE_CHECKING, Any, ClassVar

# NOC modules
from noc.core.collection.config import CollectionConfig
from noc.core.path import safe_json_path


class CollectionMixin:
    """
    Collection synchronization contract.

    Subclasses must declare the ``_json_collection`` configuration
    and implement :meth:`to_json`. The default :meth:`get_json_path`
    builds the JSON file path from the ``name`` field; override it
    when the file name differs.

    Attributes:
        _json_collection: Collection synchronization configuration.
        name: The model field used by the default :meth:`get_json_path`.
    """

    _json_collection: ClassVar[CollectionConfig]

    if TYPE_CHECKING:

        @property
        def name(self) -> Any:
            """Model field consumed by the default get_json_path."""

            raise NotImplementedError

    def to_json(self) -> str:
        """
        Return the instance as a JSON document string.

        Returns:
            JSON string for the collection file.
        """
        msg = f"{type(self).__name__} must implement to_json()"
        raise NotImplementedError(msg)

    def get_json_path(self) -> Path:
        """
        Return the JSON file path for the instance.

        Returns:
            Path relative to the collection directory.
        """
        return safe_json_path(self.name)
