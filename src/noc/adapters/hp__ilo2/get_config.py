# ---------------------------------------------------------------------
# HP.iLO2.get_config
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.adapters.igetconfig import BaseGetConfig, GetConfigItem

from .profile import HPiLO2Profile


class Script(BaseGetConfig[HPiLO2Profile]):
    name = "HP.iLO2.get_config"

    EXCLUDE_TARGETS = {"/map1/firmware1", "/map1/log1"}

    def walk(self, dir):
        r = self.cli(f"show {dir}").split("\n")
        if r[0] != "status=0" and r[1] != "status_tag=COMMAND COMPLETED":
            return []
        r = r[5:]

        state = None
        targets = []
        properties = []
        for line in r:
            line = line.strip()
            if line in ["Targets", "Properties", "Verbs"]:
                state = line
                continue
            if not line:
                continue
            if state == "Targets":
                targets.append(line)
            elif state == "Properties":
                properties.append(line)
        result = [(dir, [p.split("=", 1) for p in properties if "=" in p])]
        for t in targets:
            path = f"{dir}/{t}"
            if path in self.EXCLUDE_TARGETS:
                continue
            result += self.walk(path)
        return result

    def execute_cli(self, **kwargs) -> list[GetConfigItem] | str:
        r = []
        for dir, args in self.walk("/map1"):
            if not args:
                continue
            r.append(f"set {dir} {' '.join((f'{k}={v}' for k, v in args))}")
        config = "\n".join(sorted(r))
        return self.cleaned_config(config)
