# ----------------------------------------------------------------------
# MatchersProxy
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.matcher import match


class MatchersProxy:
    def __init__(self, obj) -> None:
        self._object = obj
        self._data = None

    def _rebuild(self) -> None:
        # Build version structure
        version = {}
        if self._object.vendor:
            version["verndor"] = self._object.vendor.code
        if self._object.platform:
            version["platform"] = self._object.platform.name
        if self._object.version:
            version["version"] = self._object.version.version
        if self._object.software_image:
            version["image"] = self._object.software_image
        # Compile matchers
        matchers = self._object.get_profile().matchers
        self._data = {m: match(version, matchers[m]) for m in matchers}

    def __getattr__(self, name):
        if self._data is None:
            # Rebuild matchers
            self._rebuild()
        return self._data[name]

    def __contains__(self, item) -> bool:
        if self._data is None:
            self._rebuild()
        return item in self._data
