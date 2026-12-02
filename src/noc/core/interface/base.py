# ----------------------------------------------------------------------
# Interface base class
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from typing import Any, cast

# NOC modules
from noc.core.checkers.base import CheckResult
from noc.core.interface.parameter import BaseParameter as Parameter
from noc.core.interface.parameter import InterfaceTypeError

from .schema import from_annotation

RESERVED_NAMES = {"returns", "form", "preview", "check"}


class BaseInterfaceMetaclass(type):
    def __new__(
        mcs: type[BaseInterfaceMetaclass],
        name: str,
        bases: tuple[type[Any], ...],
        attrs: dict[str, Any],
    ) -> type[BaseInterface]:
        n = cast("type[BaseInterface]", type.__new__(mcs, name, bases, attrs))
        r = attrs.get("returns")
        if r is not None and not isinstance(r, Parameter):
            # Typed contract (TypedDict / Annotated) - lower to Parameter tree
            n.returns = from_annotation(r)
        n._INPUT_PARAMS = []  # Populated by metaclass
        n._INPUT_MAP = {}  # name -> parameter, Populated by metaclass
        n._INPUT_DEFAULTS = {}  # name -> default, populated by metaclass
        n._REQUIRED_INPUT = set()  # name of required input params
        for k in attrs:
            if k in RESERVED_NAMES:
                continue
            if issubclass(attrs[k].__class__, Parameter):
                p = attrs[k]
                n._INPUT_PARAMS.append((k, p))
                n._INPUT_MAP[k] = p
                if p.required and p.default is not None:
                    n._INPUT_DEFAULTS[k] = p.default
                if p.required:
                    n._REQUIRED_INPUT.add(k)
        return n


class BaseInterface(metaclass=BaseInterfaceMetaclass):
    form: list[dict[str, Any]] | None = None
    preview: str | None = None
    check: Any = None
    check_script: Any = None
    returns: Parameter | type | None
    # Populated by the metaclass
    _INPUT_PARAMS: list[tuple[str, Parameter]]
    _INPUT_MAP: dict[str, Parameter]
    _INPUT_DEFAULTS: dict[str, Any]
    _REQUIRED_INPUT: set[str]

    def gen_parameters(self) -> list[tuple[str, Parameter]]:
        """
        Generator yielding (parameter name, parameter instance) pairs
        """
        return self._INPUT_PARAMS

    @property
    def has_required_params(self) -> bool:
        return any(p for n, p in self.gen_parameters() if p.required)

    def clean(self, __profile: Any = None, /, **kwargs: Any) -> dict[str, Any]:
        """
        Clean up all parameters except "returns"
        """
        out = self._INPUT_DEFAULTS.copy()
        for k in kwargs:
            param = self._INPUT_MAP.get(k)
            if param:
                value = kwargs[k]
                # Skip Nones
                if value is None:
                    continue
                # Clean parameter
                try:
                    if __profile:
                        out[k] = param.script_clean_input(__profile, value)
                    else:
                        out[k] = param.clean(value)
                except InterfaceTypeError as e:
                    msg = f"Invalid value for '{k}': {e}"
                    raise InterfaceTypeError(msg) from e
            elif k != "__profile":
                # Not found, pass as-is
                out[k] = kwargs[k]
        # Check all required parameters present
        missed = self._REQUIRED_INPUT - set(out)
        if missed:
            msg = f"Parameter '{missed.pop()}' required"
            raise InterfaceTypeError(msg)
        return out

    def clean_result(self, result: Any) -> Any:
        """
        Clean up returned result
        """
        rp = getattr(self, "returns", None)
        if rp:
            return rp.clean(result)
        return result

    def script_clean_input(self, __profile: Any, /, **kwargs: Any) -> dict[str, Any]:
        return self.clean(__profile, **kwargs)

    def script_clean_result(self, __profile: Any, /, result: Any) -> Any:
        rp = getattr(self, "returns", None)
        if rp:
            return rp.script_clean_result(__profile, result)
        return result

    def template_clean_result(self, __profile: Any, /, result: Any) -> Any:
        return result

    def requires_input(self) -> bool:
        for n, p in self.gen_parameters():
            return True
        return False

    def get_form(self) -> list[dict[str, Any]]:
        if self.form:
            return self.form
        r: list[dict[str, Any]] = []
        for n, p in self.gen_parameters():
            r.append(p.get_form_field(n))
        return r

    @classmethod
    def get_choices(cls, path: str) -> list[str] | set[str]:
        """
        Get the allowed values (choices) of a parameter in the returns
        contract, addressed by a dot-separated path through nested
        `attrs` fields. List containers are traversed through their
        `element` automatically.

        Args:
            path: dot-separated parameter path, i.e. "type" or
                "interfaces.subinterfaces.tunnel.type"

        Returns:
            The `choices` of the target parameter, unchanged

        Examples:
            ```python
            IGetCPE.get_choices("type")
            IGetInterfaces.get_choices("interfaces.type")
            ```
        """
        p = getattr(cls, "returns", None)
        if p is None:
            msg = f"{cls.__name__} has no returns contract"
            raise ValueError(msg)
        for part in path.split("."):
            e = getattr(p, "element", None)
            while isinstance(e, Parameter):
                p = e
                e = getattr(p, "element", None)
            attrs = getattr(p, "attrs", None)
            if not isinstance(attrs, dict) or part not in attrs:
                msg = f"Cannot resolve '{part}' in {cls.__name__}:{path}"
                raise ValueError(msg)
            p = attrs[part]
        e = getattr(p, "element", None)
        while isinstance(e, Parameter):
            p = e
            e = getattr(p, "element", None)
        choices = getattr(p, "choices", None)
        if not choices:
            msg = f"Parameter at {cls.__name__}:{path} has no choices"
            raise ValueError(msg)
        return choices

    def get_check_params(self, check: Any) -> dict[str, Any]:
        """Convert check args to script param"""
        return {}

    def clean_check_result(self, check: Any, result: Any) -> CheckResult:
        """"""
        msg = "Check not supported with script"
        raise NotImplementedError(msg)
