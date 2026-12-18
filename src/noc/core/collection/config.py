# Copyright (C) 2007-2026 The NOC Project
# See the file "readme.rst" for information
# about copyright and the BSD License

# Python modules
from dataclasses import dataclass
from typing import Protocol, TypeGuard


@dataclass(kw_only=True, slots=True)
class CollectionConfig:
    """
    Collection synchronization configuration.

    Declared on a model class as a ``_json_collection`` class attribute:

    ```py
    _json_collection = CollectionConfig(
        name="wf.states",
        depends_on=["wf.workflows"],
        unique_fields=[("workflow", "name")],
    )
    ```

    Attributes:
        name: Target collection name.
        depends_on: Collection names that must be synchronized before this one.
        unique_fields: Fields that uniquely identify a record.
    """

    name: str
    depends_on: list[str] | None = None
    unique_fields: list[str | tuple[str, ...]] | None = None


class CollectionModel(Protocol):
    """A model class declaring the _json_collection configuration."""

    _json_collection: CollectionConfig


def has_collection_config(model: object) -> TypeGuard[CollectionModel]:
    """
    Check whether the model class declares _json_collection configuration.

    Args:
        model: Model class.

    Returns:
        True if the configuration is declared, False otherwise.
    """
    return hasattr(model, "_json_collection")


def get_collection_config(model: object) -> CollectionConfig:
    """
    Return the collection configuration declared on the model class.

    Args:
        model: Model class.

    Returns:
        Collection configuration.

    Raises:
        ValueError: If the model does not declare _json_collection.
    """
    if not has_collection_config(model):
        msg = f"Model {model} does not declare _json_collection"
        raise ValueError(msg)
    return model._json_collection
