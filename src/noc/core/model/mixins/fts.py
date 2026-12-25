# ----------------------------------------------------------------------
# FTS mixin: full-text search contract and signal wiring
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

"""
Full-text search support.

FTSData
    The FTS index payload returned by ``get_index()``: title,
    content, card and labels.

FTSMixin
    Mixin declaring that a model supports full-text search (FTS):
    the ``get_index()`` index payload (``FTSData | None``) and the
    ``get_search_result_url()`` card URL.

Subclasses must implement both methods. Both Django models and
MongoEngine documents get the ``post_save``/``post_delete`` wiring
to the ``TextIndex`` collection automatically; the handlers accept
the store-specific signal arguments.
"""

# Python modules
from dataclasses import dataclass, field
from types import ModuleType

# Third-party modules
from django.db.models import signals as django_signals
from mongoengine.document import Document


@dataclass(frozen=True)
class FTSData:
    """
    Full-text search index payload.

    Attributes:
        title: Short title
        content: Content to search
        card: Card to show in search results
        labels: List of tags
    """

    title: str
    content: str
    card: str
    labels: list[str] = field(default_factory=list)


class FTSMixin:
    """
    Full-text search support.

    Subclasses must implement ``get_index()`` returning
    ``FTSData | None`` (``None`` disables indexing for the object)
    and the ``get_search_result_url()`` classmethod (the card URL
    for search results). Both are declared here as stubs raising
    ``NotImplementedError``; ``__init_subclass__`` enforces the
    override at class creation.

    Both Django models and MongoEngine documents get the
    ``post_save``/``post_delete`` wiring to the ``TextIndex``
    collection automatically.
    """

    def get_index(self) -> FTSData | None:
        """
        Return the FTS index payload.

        Subclasses must override. ``None`` disables indexing for
        the object.

        Returns:
            FTSData payload or None
        """
        raise NotImplementedError

    @classmethod
    def get_search_result_url(cls, obj_id) -> str:
        """
        Return the card URL for a search result.

        Subclasses must override.

        Args:
            obj_id: The object id to build the URL for

        Returns:
            Card URL
        """
        raise NotImplementedError

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        for name in ("get_index", "get_search_result_url"):
            if not _is_overridden(cls, name):
                msg = f"{cls.__name__} must implement {name}()"
                raise TypeError(msg)
        if issubclass(cls, Document):
            # Third-party modules
            from mongoengine import signals as mongo_signals

            _wire_signals(mongo_signals, cls)
        else:
            _wire_signals(django_signals, cls)


def _is_overridden(cls: type, name: str) -> bool:
    """
    Check whether the class overrides the ``FTSMixin`` stub method.

    Args:
        cls: The class to check
        name: The method name

    Returns:
        True if the method is defined outside ``FTSMixin``
    """
    for klass in cls.__mro__:
        if name in klass.__dict__:
            return klass is not FTSMixin
    return False


def _wire_signals(signals: ModuleType, cls: type[FTSMixin]) -> None:
    """
    Connect the FTS signal handlers for the model class.

    Lazy import: core must not import ``noc.models`` at module level.

    Args:
        signals: The store signal module (Django or MongoEngine).
        cls: The model class.
    """
    # NOC modules
    from noc.models.textindex import TextIndex

    # weak=False: the classmethod bound method is transient and
    # would be garbage-collected with the default weak reference
    signals.post_save.connect(TextIndex.on_update_model, sender=cls, weak=False)
    signals.post_delete.connect(TextIndex.on_delete_model, sender=cls, weak=False)
