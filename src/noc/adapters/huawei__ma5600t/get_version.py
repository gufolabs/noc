# ---------------------------------------------------------------------
# Huawei.MA5600T.get_version
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
from typing import Any, cast

# NOC modules
from noc.core.adapters.get_version import BaseGetVersion, GetVersion

from .profile import HuaweiMA5600TProfile


class Script(BaseGetVersion[HuaweiMA5600TProfile]):
    name = "Huawei.MA5600T.get_version"
    cache = True

    rx_ver1 = re.compile(
        r"^\s*(?P<platform>[UM]A\S+)(?P<version>V\d+R\d+\S*)\s*.+\n"
        r"(^\s*PRODUCT (?P<platform1>MA\S+)\s*\n)?",
        re.MULTILINE,
    )
    rx_ver2 = re.compile(
        r"^\s*VERSION\s*:\s*MA\S+(?P<version>V\d+R\d+\S+)\s*\n"
        r".+?"
        r"^\s*PRODUCT\s+(\:\s*)?(?P<platform>MA\S+)\s*\n",
        re.MULTILINE | re.DOTALL,
    )
    rx_ver3 = re.compile(
        r"^\s*VERSION\s*:\s*(?P<platform>(MA|UA)\S+)(?P<version>V\d+R\d+\S+)\s*\n", re.MULTILINE
    )
    rx_patch = re.compile(r"\s*PATCH\s*:\s*(?P<patch>.+)$", re.MULTILINE)

    def execute_cli(self, **kwargs: Any) -> GetVersion:
        v = self.cli("display version")
        match = self.rx_ver1.search(v)
        if match:
            platform = match.group("platform")
            platform1 = match.group("platform1")
            if platform1 and platform1 != platform:
                platform = platform1
            r = {"vendor": "Huawei", "platform": platform, "version": match.group("version")}
        else:
            match = self.rx_ver2.search(v)
            if match:
                r = {
                    "vendor": "Huawei",
                    "platform": match.group("platform"),
                    "version": match.group("version"),
                }
            else:
                match = self.ensure_search(self.rx_ver3, v)
                r = {
                    "vendor": "Huawei",
                    "platform": match.group("platform"),
                    "version": match.group("version"),
                }
        if self.rx_patch.search(v):
            r["attributes"] = {
                "Patch Version": self.ensure_search(self.rx_patch, v).group("patch").strip()
            }
        return cast("GetVersion", r)
