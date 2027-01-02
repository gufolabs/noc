# ----------------------------------------------------------------------
# Function matcher
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import re
from collections.abc import Callable, Iterable
from functools import partial
from typing import Any, cast

# NOC modules
# NOC Modules
from noc.core.text import alnum_key

NEGATIVE_SUFFIX = "_ne"


def match(ctx: dict[str, list | str | int], expr: dict[str, Any]) -> bool:
    return build_matcher(expr)(ctx)


def get_matcher(op: str, field: str, value: Any) -> Callable:
    """getting matcher function by operation"""
    # Negative
    inverse = False
    if op.endswith(NEGATIVE_SUFFIX):
        op = op[:-3]
        inverse = True
    if op not in matchers:
        msg = f"Unknown matcher: {op}"
        raise ValueError(msg)
    if isinstance(value, str) and value.startswith("=="):
        return partial(match_ctx, value[2:], partial(matchers[op], field=field))
    # Clean Argument
    match op:
        case "$regex":
            value = re.compile(value)
        case "$in" | "$all" | "$any":
            value = frozenset(v for v in value)
        case "$eq" | "$ne":
            pass
        case "$gt" | "$gte" | "$lt" | "$lte":
            if field == "version":
                value = alnum_key(value)
            else:
                value = int(value)
        case _:
            value = alnum_key(value)
    if field == "caps":
        # For caps - context is dict. Maybe add has_key matcher
        op = "$any"
    elif field == "version" and op in {"$gt", "$gte", "$lt", "$lte"}:
        return partial(cast("Callable[..., Any]", match_version), value, op)
    matcher = cast("Callable[..., Any]", matchers[op])
    if inverse:
        return partial(match_inverse, partial(matcher, value, field))
    return partial(matcher, value, field)


def match_ctx(cv: str, handler: Callable, ctx: dict[str, Any]) -> bool:
    if cv not in ctx:
        return False
    return handler(cv=ctx[cv], ctx=ctx)


def match_version(cv: str, op: str, ctx: dict[str, Any]) -> bool:
    match op:
        case "$gt":
            return alnum_key(ctx["version"]) > cv
        case "$lt":
            return alnum_key(ctx["version"]) < cv
        case "$gte":
            return alnum_key(ctx["version"]) >= cv
        case "$lte":
            return alnum_key(ctx["version"]) <= cv
        case _:
            msg = "Unknown operation"
            raise ValueError(msg)


def iter_matchers(expr: dict[str, Any]) -> Iterable[Callable]:
    for field, matcher in expr.items():
        if field == "$or":
            yield partial(match_or, tuple(build_matcher(m) for m in matcher))
        elif not isinstance(matcher, dict):
            # yield partial(match_eq, matcher, field)
            yield get_matcher("$eq", field, matcher)
        else:
            for op, value in matcher.items():
                yield get_matcher(op, field, value)


def build_matcher(expr: dict[str, Any]) -> Callable:
    """Build matcher function by expression"""
    # If not tuple, matcher works one time
    return partial(match_and, tuple(iter_matchers(expr)))


def match_or(c_iter: tuple[Callable, ...], ctx: dict[str, Any]) -> bool:
    for c in c_iter:
        try:
            if c(ctx):
                return True
        except KeyError:
            return False
        except TypeError as e:
            msg = f"Not supported operation for field: {c}"
            raise AssertionError(msg) from e
    return False


def match_and(c_iter: tuple[Callable, ...], ctx: dict[str, Any]) -> bool:
    for c in c_iter:
        try:
            if not c(ctx):
                return False
        except KeyError:
            return False
        except TypeError as e:
            msg = f"Not supported operation for field: {c}"
            raise AssertionError(msg) from e
    return True


def match_regex(rx: re.Pattern, field: str, ctx: dict[str, Any]) -> bool:
    return bool(rx.search(ctx[field]))


def match_in(c_iter: frozenset, field: str, ctx: dict[str, Any]) -> bool:
    return ctx[field] in c_iter


def match_all(c_iter: frozenset, field: str, ctx: dict[str, Any]) -> bool:
    return not bool(c_iter - set(ctx[field]))


def match_any(c_iter: frozenset, field: str, ctx: dict[str, Any]) -> bool:
    return bool(set(ctx[field]).intersection(c_iter))


def match_gt(cv: str, field: str, ctx: dict[str, Any]) -> bool:
    return ctx[field] > cv


def match_gte(cv: str, field: str, ctx: dict[str, Any]) -> bool:
    return ctx[field] >= cv


def match_lt(cv: str, field: str, ctx: dict[str, Any]) -> bool:
    return ctx[field] < cv


def match_lte(cv: str, field: str, ctx: dict[str, Any]) -> bool:
    return ctx[field] <= cv


def match_eq(cv: str, field: str, ctx: dict[str, Any]) -> bool:
    return ctx[field] == cv


def match_ne(cv: str, field: str, ctx: dict[str, Any]) -> bool:
    return ctx[field] != cv


def match_inverse(matcher: Callable, *args, **kwargs) -> bool:
    return not matcher(*args, **kwargs)


matchers = {
    "$regex": match_regex,
    "$in": match_in,
    "$any": match_any,
    "$all": match_all,
    "$gt": match_gt,
    "$gte": match_gte,
    "$lt": match_lt,
    "$lte": match_lte,
    "$eq": match_eq,
    "$ne": match_ne,
}
