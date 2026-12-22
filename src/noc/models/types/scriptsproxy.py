# ----------------------------------------------------------------------
# ScriptsProxy
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from collections.abc import Iterator
from typing import Any

# NOC modules
from noc.core.script.caller import ScriptCaller
from noc.core.script.loader import loader as script_loader


# object.scripts. ...
class ScriptsProxy:
    def __init__(self, obj, caller=None) -> None:
        self._object = obj
        self._cache: dict[str, Any] = {}
        self._caller = caller or ScriptCaller

    def __getattr__(self, name: str) -> Any:
        if name in self._cache:
            return self._cache[name]
        if not script_loader.has_script(f"{self._object.profile.name}.{name}"):
            msg = f"Invalid script {name}"
            raise AttributeError(msg)
        cw = self._caller(self._object, name)
        self._cache[name] = cw
        return cw

    def __getitem__(self, item: str) -> Any:
        return getattr(self, item)

    def __contains__(self, item: str) -> bool:
        """Check object has script name"""
        if "." not in item:
            # Normalize to full name
            item = f"{self._object.profile.name}.{item}"
        return script_loader.has_script(item)

    def __iter__(self) -> Iterator[str]:
        prefix = self._object.profile.name + "."
        return (x.split(".")[-1] for x in script_loader.iter_scripts() if x.startswith(prefix))
