# ---------------------------------------------------------------------
# ComponentHub
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import logging
from typing import (
    Any,
)

# NOC modules
from noc.core.handler import get_handler
from noc.models import get_model
from noc.models.alarmclass import AlarmClass
from noc.models.managedobject import ManagedObject
from noc.models.types.alarmcomponent import AlarmComponent


class ComponentHub:
    """
    Resolve Model instance by Alarm Vars data
    If component not find on the system - return None
    If getting component not in AlarmClass - raise AttributeError
    """

    def __init__(
        self,
        alarm_class: AlarmClass,
        managed_object: ManagedObject,
        vars: dict[str, Any] | None = None,
    ) -> None:
        self.logger = logging.getLogger(__name__)
        self.__alarm_class = alarm_class
        self.__managed_object = managed_object
        self.__vars = vars or {}
        self.__components: dict[str, Any] = {}
        self.__all_components: set[str] | None = None

    def get_resources(self) -> list[str]:
        """Return resources"""
        r = []
        for c in self.__alarm_class.components:
            res = getattr(self, c.name)
            if res and hasattr(res, "as_resource"):
                r.append(res.as_resource())
        self.__refresh_all_components()
        return r

    def get(self, name: str, default: Any | None = None) -> Any | None:
        if name in self.__components:
            return self.__components[name] if self.__components[name] is not None else default
        self.__refresh_all_components()
        if name not in self.__all_components:
            if default is None:
                raise AttributeError
            return default
        try:
            v = self.__get_component(name)
        except Exception as e:
            self.logger.error("[%s] Error when getting component: %s", name, e)
            v = None
        self.__components[name] = v
        return v if v is not None else default

    def __getitem__(self, name: str) -> Any:
        v = self.get(name)
        if v is None:
            raise KeyError
        return v

    def __getattr__(self, name: str, default: Any | None = None) -> Any | None:
        v = self.get(name)
        # if v is None and default is None:
        #     raise AttributeError
        return default if v is None else v

    def __contains__(self, name: str) -> bool:
        try:
            return self.get(name) is not None
        except AttributeError:
            return False

    def __get_component(self, name: str) -> Any | None:
        for c in self.__alarm_class.components:
            if c.name != name:
                continue
            if c.model.startswith("noc.custom"):
                model = get_handler(c.model)
            else:
                model = get_model(c.model)
            if not isinstance(model, AlarmComponent):
                # Model has not supported component interface
                break
            args = {"managed_object": self.__managed_object}
            for arg in c.args:
                if arg["var"] in self.__vars:
                    args[arg["param"]] = self.__vars[arg["var"]]
            return model.get_component(**args)

    def __refresh_all_components(self) -> None:
        if self.__all_components is not None:
            return
        self.__all_components = {c.name for c in self.__alarm_class.components}
