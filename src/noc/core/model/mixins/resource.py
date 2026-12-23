# ----------------------------------------------------------------------
# Resource mixin: resource reference prefix
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

"""
Resource reference support.

ResourceMixin
    Mixin declaring that a model is addressable via a resource
    reference (``<prefix>:<id>[:<path>]``). The prefix is declared
    in the ``resource_prefix`` ClassVar; the inherited
    ``as_resource()`` method builds the reference used by
    ``noc.core.resource.from_resource()``.
"""

# Python modules
from typing import TYPE_CHECKING, Any, ClassVar


class ResourceMixin:
    """
    Resource reference support.

    Subclasses declare the ``resource_prefix`` ClassVar (e.g.
    ``"o"``). The inherited ``as_resource()`` builds the
    ``<prefix>:<id>[:<path>]`` reference; models without a
    prefix are not resource-addressable.
    """

    resource_prefix: ClassVar[str | None] = None

    if TYPE_CHECKING:
        # Host contract: both Django models and MongoEngine documents
        # expose an ``id`` attribute
        id: Any

    def as_resource(self, path: str | None = None) -> str:
        """
        Convert the instance to the resource reference.

        Args:
            path: Optional subcomponent path.

        Returns:
            Resource reference
        """
        assert self.resource_prefix is not None
        if path:
            return f"{self.resource_prefix}:{self.id}:{path}"
        return f"{self.resource_prefix}:{self.id}"
