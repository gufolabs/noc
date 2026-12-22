# ---------------------------------------------------------------------
# PathInfo embedded model
# ---------------------------------------------------------------------
# Copyright (C) 2007-2025 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from enum import Enum

# NOC modules
from noc.core.feature import Feature

HAS_FGALARMS = Feature.FGALARMS.is_active()
HAS_CHANNEL = Feature.CHANNEL.is_active()


def _is_required_index(x: str | tuple[str, ...]) -> bool:
    """Check if index is allowed by feature gates."""
    if isinstance(x, tuple) and sum(1 for v in x if "resource_path." in v) == 2:
        return HAS_FGALARMS
    return True


class PathCode(Enum):
    """
    Code for PathItem.

    Arguments:
        OBJECT: Object.
        CHANNEL: Channel.
        ADM_DOMAIN: Administrative domain.
        SEGMENT: Network Segmwent.
    """

    OBJECT = "o"
    CHANNEL = "c"
    ADM_DOMAIN = "a"
    SEGMENT = "s"
