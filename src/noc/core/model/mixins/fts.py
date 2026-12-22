# ----------------------------------------------------------------------
# FTS mixin: full-text search contract and signal wiring
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

"""
Full-text search support.

FTSMixin
    Mixin declaring that a model supports full-text search (FTS):
    the ``get_index()`` index payload and the
    ``get_search_result_url()`` card URL.

Subclasses must implement both methods. Django models get the
``post_save``/``post_delete`` wiring to the ``TextIndex`` collection
automatically; MongoEngine documents must call
``TextIndex.update_index()`` themselves (the mixin does not wire
Mongo signals).
"""

# Third-party modules
from django.db.models import signals as django_signals
from mongoengine.document import Document


class FTSMixin:
    """
    Full-text search support.

    Subclasses must implement ``get_index()`` (the index payload;
    ``None`` disables indexing) and the ``get_search_result_url()``
    classmethod (the card URL for search results).

    Django models automatically get ``post_save``/``post_delete``
    signal wiring to the ``TextIndex`` collection. MongoEngine
    documents must call ``TextIndex.update_index()`` themselves.
    """

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        assert hasattr(cls, "get_index"), f"{cls.__name__} must implement get_index()"
        assert hasattr(cls, "get_search_result_url"), (
            f"{cls.__name__} must implement get_search_result_url()"
        )
        # MongoEngine documents are not auto-wired; they must call
        # TextIndex.update_index() themselves
        if issubclass(cls, Document):
            return
        # NOC modules (lazy import: core must not import noc.models at
        # module level)
        from noc.models.textindex import TextIndex

        # weak=False: the classmethod bound method is transient and
        # would be garbage-collected with the default weak reference
        django_signals.post_save.connect(TextIndex.on_update_model, sender=cls, weak=False)
        django_signals.post_delete.connect(TextIndex.on_delete_model, sender=cls, weak=False)
