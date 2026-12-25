# ---------------------------------------------------------------------
# SuggestProfile
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from dataclasses import dataclass
from typing import ClassVar, Literal

# Third-party modules
import cachetools


@dataclass(frozen=True)
class SuggestProfile:
    method: Literal["snmp_v2c_get", "http_get", "https_get"]
    param: str
    match: Literal["eq", "contains", "re"]
    value: str
    profile: str
    preference: int
    name: str | None = None

    _re_cache: ClassVar[dict[str, str]] = {}

    @classmethod
    @cachetools.cached(_re_cache)
    def get_re(cls, regexp):
        return re.compile(regexp)

    def is_match(self, result: str) -> bool:
        """
        Returns True when result matches value
        """
        if self.match == "eq":
            return result == self.value
        if self.match == "contains":
            return self.value in result
        if self.match == "re":
            return bool(self.get_re(self.value).search(result))
        # self.logger.error("Invalid match method '%s'. Ignoring", self.method)
        return False

    @property
    def query_key(self) -> tuple[str, str, int]:
        return self.method, self.param, self.preference
