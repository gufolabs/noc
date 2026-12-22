# ---------------------------------------------------------------------
# ObjectQuerySet
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import warnings

# Third-party modules
from mongoengine.queryset.queryset import QuerySet

# NOC modules
from noc.core.deprecations import RemovedInNOC2501Warning


class ObjectQuerySet(QuerySet):
    """Fix Object.container usage"""

    def __call__(self, q_obj=None, **query):
        legacy = [k for k in query if k.startswith("container")]
        if legacy:
            # Rewrite container queryes
            warnings.warn(
                "Object.container is deprecated and will be removed in NOC 25.1",
                RemovedInNOC2501Warning,
                stacklevel=2,
            )
            for q in legacy:
                query[f"parent{q[9:]}"] = query.pop(q)
            query["parent_connection__exists"] = False
        return super().__call__(q_obj, **query)
