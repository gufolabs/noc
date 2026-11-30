# ---------------------------------------------------------------------
# Pretty JSON formatter
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Future imports
from __future__ import annotations

# Python modules
import uuid
from collections.abc import Collection

# NOC modules
from noc.core.escape import json_escape


def _indent_at(text: str, prefix: str) -> str:
    """
    Indent each line of a text with a prefix.

    Args:
        text: Input text
        prefix: Indentation prefix (empty string for level 0)

    Returns:
        The indented text
    """
    if not prefix:
        return text
    return prefix + text.replace("\n", "\n" + prefix)


def _convert(
    value: object,
    level: int,
    order: Collection[str] | None,
) -> str:
    """
    Convert a Python object to a pretty-printed JSON fragment.

    Args:
        value: Value to serialize
        level: Current indentation level
        order: Optional preferred ordering for dictionary keys

    Returns:
        Pretty-printed JSON fragment
    """
    p = " " * level if level else ""
    match value:
        case None:
            return p + "null"
        case str():
            return p + f'"{json_escape(value)}"'
        case bool():
            return p + ("true" if value else "false")
        case int() | float():
            return p + str(value)
        case uuid.UUID():
            return p + f'"{value}"'
        case list():
            if not value:
                return p + "[]"
            items = [_convert(item, 0, order) for item in value]
            limit = 72 - level - (len(items) - 1) * 2
            total = 0
            for item in items:
                total += len(item)
                if total > limit:
                    break
            if total > limit:
                p4 = " " * (level + 4)
                sep = "\n" + p4
                parts: list[str] = []
                for item in items:
                    if parts:
                        parts.append(",\n")
                    parts.append(p4)
                    parts.append(item.replace("\n", sep))
                body = "".join(parts)
                if p:
                    return p + "[\n" + body + "\n" + p + "]"
                return "[\n" + body + "\n]"
            return _indent_at("[" + ", ".join(items) + "]", p)
        case dict():
            if not value:
                return p + "{}"
            keys = sorted(value)
            if order:
                keys = [k for k in order if k in value] + [k for k in keys if k not in order]
            parts = []
            for key in keys:
                if parts:
                    parts.append(",\n")
                parts.append(_convert(key, 0, order))
                parts.append(": ")
                parts.append(_convert(value[key], 0, order))
            body = "".join(parts)
            s4 = "    "
            t = "{\n" + s4 + body.replace("\n", "\n" + s4) + "\n}"
            return _indent_at(t, p)
        case _:
            msg = f"Cannot encode {type(value).__name__}: {value!r}"
            raise TypeError(msg)


def to_json(
    value: object,
    order: Collection[str] | None = None,
) -> str:
    """
    Serialize an object to pretty-printed JSON.

    Supported types are ``None``, ``str``, ``bool``, ``int``, ``float``,
    ``uuid.UUID``, ``list``, and ``dict``.

    Args:
        value: Value to serialize
        order: Optional preferred ordering for dictionary keys. Keys not
            listed here are appended in sorted order.

    Returns:
        Pretty-printed JSON terminated by a trailing newline.

    Raises:
        TypeError: If the value contains an unsupported type.
    """
    result = _convert(value, 0, order)
    return result if result.endswith("\n") else f"{result}\n"
