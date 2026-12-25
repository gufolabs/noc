# ----------------------------------------------------------------------
# PostgreSQL utilities
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

"""
PostgreSQL utilities shared across NOC.
"""

# Python modules
import datetime as dt
import math

__all__ = ["execute_values"]


def _quote(value) -> str:
    """
    Render a Python value as a PostgreSQL literal.

    Args:
        value: Value to render.
    Returns:
        PostgreSQL literal string.
    Raises:
        TypeError: If the value type is not supported.
    """
    if value is None:
        return "NULL"
    if isinstance(value, bool):
        return "TRUE" if value else "FALSE"
    if isinstance(value, int):
        return str(value)
    if isinstance(value, float):
        if not math.isfinite(value):
            msg = f"Non-finite float for execute_values: {value!r}"
            raise TypeError(msg)
        return repr(value)
    if isinstance(value, str):
        return "'" + value.replace("'", "''") + "'"
    if isinstance(value, dt.datetime):
        s = value.strftime("%Y-%m-%d %H:%M:%S")
        if value.microsecond:
            s += f".{value.microsecond:06d}"
        if value.tzinfo is not None and value.utcoffset():
            total = int(value.utcoffset().total_seconds())
            sign = "-" if total < 0 else "+"
            hours, minutes = divmod(abs(total), 3600)
            s += f"{sign}{hours:02d}:{minutes // 60:02d}"
        return f"'{s}'"
    if isinstance(value, dt.date):
        return "'" + value.strftime("%Y-%m-%d") + "'"
    if isinstance(value, bytes):
        return "'\\x" + value.hex() + "'"
    if isinstance(value, (list, tuple)):
        return "{" + ",".join(_quote_array_item(x) for x in value) + "}"
    msg = f"Unsupported value type for execute_values: {type(value)!r}"
    raise TypeError(msg)


def _quote_array_item(value) -> str:
    """
    Render a single element of a PostgreSQL array literal.

    Args:
        value: Element to render.
    Returns:
        Array literal element string.
    Raises:
        TypeError: If the value type is not supported.
    """
    if value is None:
        return "NULL"
    if isinstance(value, (bool, int, float)):
        return _quote(value)
    if isinstance(value, str):
        return '"' + value.replace("\\", "\\\\").replace('"', '\\"') + '"'
    msg = f"Unsupported array element type for execute_values: {type(value)!r}"
    raise TypeError(msg)


def execute_values(cur, sql: str, argslist, page_size: int = 100) -> None:
    """
    Execute a statement using :sql:`VALUES` with a sequence of parameters.

    Driver-independent equivalent of ``psycopg2.extras.execute_values``
    (psycopg 3 has no ``execute_values``). Values are rendered as PostgreSQL
    literals client-side, so the statement must be trusted.

    Args:
        cur: Database cursor to execute the query on.
        sql: Query to execute. Must contain a single ``%s`` placeholder,
             which is replaced by a ``VALUES`` list.
        argslist: Sequence of sequences with the arguments to send to the query.
        page_size: Maximum number of rows to include in every statement.
    Returns:
        None.
    Raises:
        ValueError: If the statement does not contain a single ``%s`` placeholder.
    """
    if sql.count("%s") != 1:
        msg = "sql statement must contain a single %s placeholder"
        raise ValueError(msg)
    pre, post = sql.split("%s", 1)
    for i in range(0, len(argslist), page_size):
        page = argslist[i : i + page_size]
        values = ",".join("(" + ",".join(_quote(v) for v in row) + ")" for row in page)
        cur.execute(pre + values + post)
