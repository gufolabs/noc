# ----------------------------------------------------------------------
# GetJsonPath protocol
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 Gufo Labs
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from pathlib import Path
from typing import Protocol

# NOC modules
from noc.core.collection.config import CollectionConfig


class ToJson(Protocol):
    """
    Saving to collections support.

    Must implement:
    - _json_collection - collection configuration (see CollectionConfig)
    - get_json_path() - relative path in collection
    - to_json() - collection content.
    """

    _json_collection: CollectionConfig

    def get_json_path(self) -> Path: ...
    def to_json(self) -> str: ...
