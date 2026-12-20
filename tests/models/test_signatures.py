# ----------------------------------------------------------------------
# Test models' method signatures
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import inspect
from typing import Self

# Third-party modules
import pytest

# NOC modules
from noc.models import DB_MODEL_TYPE, is_document


def int_or_oid(x) -> str:
    if is_document(x):
        return "str | bson.objectid.ObjectId"
    return "int"


@pytest.mark.parametrize(
    ("name", "args"),
    [
        pytest.param(
            "get_by_id",
            [("oid", int_or_oid)],
            id="get_by_id",
        ),
        pytest.param(
            "get_by_name",
            [("name", "str")],
            id="get_by_name",
        ),
        pytest.param(
            "get_by_code",
            [("code", "str")],
            id="get_by_code",
        ),
        pytest.param(
            "get_by_bi_id",
            [("bi_id", "int")],
            id="get_by_bi_id",
        ),
    ],
)
def test_get_by_signatures(all_models: DB_MODEL_TYPE, name: str, args) -> None:
    model = all_models
    method = getattr(model, name, None)
    if not method:
        pytest.skip(f"No {name} method")
    # Check classmethod
    assert method.__self__ is model, f"{name} must be @classmethod"
    # Check parameters signature
    sig = inspect.signature(method, eval_str=True)
    for param_name, param_type in args:
        assert param_name in sig.parameters, f"Parameter `{param_name}` is missed"
        param = sig.parameters[param_name]
        assert param.annotation is not inspect._empty, (
            f"Parameter `{param_name}` has no type annotation"
        )
        if inspect.isclass(param.annotation):
            pa = param.annotation.__name__
        else:
            pa = str(param.annotation)
        if callable(param_type):
            param_type = param_type(model)
        assert pa == param_type, (
            f"Parameter `{param_name}` must be `{param_type!s}`. Current is `{pa}`"
        )
    # Check return type signature
    # get_by_id and get_by_bi_id may be inherited from the by_id and BI sync
    # mixins, where the return type is annotated with Self rather than the
    # concrete model
    assert sig.return_annotation in (model | None, Self | None), (
        f"{name}: return type must be {model | None!s} (or Self | None when "
        f"inherited from a mixin). Current is {sig.return_annotation!r}"
    )
