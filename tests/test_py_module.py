# ---------------------------------------------------------------------
# Test python module loading
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import ast
import importlib
import re
from collections.abc import Generator, Iterable
from contextlib import contextmanager
from itertools import chain
from pathlib import Path
from typing import cast

# Third-party modules
import cachetools
import mongoengine.connection
import mongoengine.document
import pytest
from django.db.backends.base.base import BaseDatabaseWrapper  # type: ignore[import-untyped]

# NOC modules
from noc.config import config
from noc.core.clickhouse.connect import ClickhouseClient
from noc.core.dcs.base import DCSBase, DCSTripwireError
from noc.core.mongo import connection as noc_mongo_connection


class DBBlockedError(RuntimeError):
    """Raised when a database is accessed while it is blocked."""


@contextmanager
def block_databases() -> Generator[None]:
    """
    Block all database access (MongoDB, PostgreSQL, ClickHouse).

    Used as an import-time guard: NOC modules must not query databases
    while being imported. In CI the infrastructure containers are
    available, so real connections would silently succeed and hide such
    bugs. The block is temporary and restored on exit.
    """

    def blocked(*args, **kwargs):
        msg = "Database access during module import"
        raise DBBlockedError(msg)

    targets = [
        # MongoDB (mongoengine)
        (mongoengine.document.Document, "_get_collection"),
        (mongoengine.document, "get_db"),
        (mongoengine.connection, "get_db"),
        (mongoengine.connection, "_get_db"),
        (mongoengine.connection, "_get_connection"),
        (noc_mongo_connection, "_get_db"),
        (noc_mongo_connection, "_get_connection"),
        # PostgreSQL (Django ORM)
        (BaseDatabaseWrapper, "ensure_connection"),
        # ClickHouse
        (ClickhouseClient, "execute"),
    ]
    saved = []
    try:
        for obj, attr in targets:
            if isinstance(obj, type) and attr in vars(obj):
                original = vars(obj)[attr]
            else:
                original = getattr(obj, attr)
            saved.append((obj, attr, original))
            setattr(obj, attr, blocked)
        yield
    finally:
        for obj, attr, original in saved:
            setattr(obj, attr, original)


# Transitonal only guard.
# Remove after step 8 of NEP-0101
assert config.noc_base.parts[-2:] == ("src", "noc"), f"Invalid {config.noc_base}"

_ALLOW_XFAIL = {
    "noc.services.login.backends.pam",
    "noc.services.web.apps.kb.parsers.mediawiki",
    "noc.gis.tile",
    "noc.core.etl.extractor.vcenter",
    "noc.core.etl.extractor.zabbix",
    "noc.services.metricscollector.paths.vmagent",
    "noc.services.metricscollector.models.vmagent",
}


def _allow_xfail(module: str) -> bool:
    """
    Check whether a module is allowed to be xfailed due to import errors.

    Args:
        module: Module name.
    """
    # VMware adapters depend on the optional pyvmomi extra
    vmware_modules = {"noc.adapters.vim", "noc.adapters.connection"}
    return (
        module in _ALLOW_XFAIL
        or module in vmware_modules
        or module.startswith("noc.adapters.vmware__")
    )


@cachetools.cached(cache={})
def get_files() -> list[Path]:
    """Get list of all Python files in the NOC package."""
    return [
        path
        for path in config.noc_base.rglob("*.py", recurse_symlinks=True)
        if not path.name.startswith(".")
    ]


INIT_PY = "__init__.py"


def iter_py_modules() -> Iterable[str]:
    """Iterate over module names."""
    root = config.noc_base.parent
    for path in get_files():
        rel = path.relative_to(root)
        if path.name == INIT_PY:
            yield ".".join(rel.parts[:-1])
        else:
            yield ".".join(rel.with_suffix("").parts)


def iter_init() -> Iterable[Path]:
    """Iterate __init__.py paths."""
    for path in get_files():
        if path.name == INIT_PY:
            yield path


@pytest.mark.parametrize("module", list(iter_py_modules()))
def test_import(module: str) -> None:
    try:
        # Module imports must not perform DCS service resolution or
        # database access. Without these guards a blocking DCS/Consul
        # resolution or a database query triggered at import time hangs
        # the test run (DCS) or silently succeeds in CI (databases),
        # hiding import-time side effects.
        with DCSBase.tripwire("DCS access during module import"), block_databases():
            m = importlib.import_module(module)
        assert m
    except DCSTripwireError as e:
        pytest.fail(f"{module}: {e}")
    except DBBlockedError as e:
        pytest.fail(f"{module}: {e}")
    except (ImportError, ModuleNotFoundError, NotImplementedError) as e:
        if _allow_xfail(module):
            pytest.xfail(str(e))
        else:
            pytest.fail(str(e))


@pytest.mark.parametrize("path", list(iter_init()))
def test_init(path: Path) -> None:
    data = path.read_text()
    if "TESTS: ALLOW_NON_EMPTY_INIT" in data:
        pytest.skip("allowed to be non-empty")
    n = cast("ast.Module", compile(data, path, "exec", ast.PyCF_ONLY_AST))
    assert bool(n.body) or not bool(data), f"{path} must be empty"


# Fully qualified class path strings, e.g. "noc.core.x.y.ClassName"
_RX_CLASS_REF = re.compile(
    r"""["'](noc\.[A-Za-z0-9_]+(?:\.[A-Za-z0-9_]+)*\.[A-Z][A-Za-z0-9_]*)["']"""
)

# Legacy config values matched by config rewriters during the deprecation
# cycle of the removed msgstream clients; the modules are gone on purpose,
# the values must stay matchable.
_ALLOW_DANGLING = {
    "noc.core.msgstream.liftbridge.LiftBridgeClient",
    "noc.core.msgstream.redpanda.RedPandaClient",
}

# (ref, relative path) pairs that are allowed to dangle: historical data
# filters, not importable handler references. Migrations (history) are
# excluded from the scan entirely.
_ALLOW_DANGLING_LOCATIONS = {
    (
        "noc.services.discovery.jobs.interval.job.IntervalDiscoveryJob",
        "src/noc/commands/job.py",
    ),
}

_REF_EXTS = (".py", ".json", ".yaml", ".yml")


def _iter_string_refs() -> Iterable[tuple[str, Path, int]]:
    """Yield (ref, path, line) for every class path string in the tree."""
    src = config.noc_base.parent
    for p in chain(
        config.noc_base.rglob("*", recurse_symlinks=True),
        (src.parent / "collections").rglob("*", recurse_symlinks=True),
    ):
        if p.suffix not in _REF_EXTS:
            continue
        # Migrations are history: stale references are expected there
        if p.is_relative_to(config.noc_base) and "migrations" in p.parts:
            continue
        try:
            text = p.read_text(encoding="utf-8")
        except UnicodeDecodeError, OSError:
            continue
        for i, line in enumerate(text.splitlines(), 1):
            for m in _RX_CLASS_REF.finditer(line):
                yield m.group(1), p, i


def _resolve_class_ref(ref: str) -> str | None:
    """Return a failure reason, or None if the reference resolves."""
    src = config.noc_base.parent
    mod_name, cls_name = ref.rsplit(".", 1)
    rel = Path(*mod_name.split("."))
    candidates = [
        p for p in (src / rel.with_suffix(".py"), src / rel / "__init__.py") if p.exists()
    ]
    if not candidates:
        return "module missing"
    rx_class = re.compile(rf"^class {re.escape(cls_name)}\b", re.MULTILINE)
    rx_import = re.compile(rf"\b{re.escape(cls_name)}\b(\s+as\s+\w+)?")
    for cand in candidates:
        text = cand.read_text(encoding="utf-8")
        if rx_class.search(text):
            return None
        # Class imported on a single-line from-import
        for im in re.finditer(r"^from .+ import .+$", text, re.MULTILINE):
            tail = im.group(0).split(" import ", 1)[1]
            if rx_import.search(tail):
                return None
        # Class imported in a parenthesized from-import
        for im in re.finditer(r"^from .+ import \(([^)]*)\)", text, re.MULTILINE | re.DOTALL):
            if rx_import.search(im.group(1)):
                return None
    return "class missing"


def test_string_class_refs() -> None:
    """
    Every fully qualified "noc.<module>.<Class>" string must resolve to an
    existing module with a class of that name (defined or imported).
    """
    failed: dict[str, list[str]] = {}
    for ref, path, line in _iter_string_refs():
        # Dynamic namespaces are loaded from MongoDB / custom directory
        if ref.startswith(("noc.pyrules.", "noc.custom.")):
            continue
        if ref in _ALLOW_DANGLING:
            continue
        rel = path.relative_to(config.noc_base.parent.parent)
        if (ref, str(rel)) in _ALLOW_DANGLING_LOCATIONS:
            continue
        reason = _resolve_class_ref(ref)
        if reason:
            failed.setdefault(ref, []).append(f"{rel}:{line} ({reason})")
    msg = "Dangling class references:\n" + "\n".join(
        f"  {ref}:\n    " + "; ".join(v) for ref, v in sorted(failed.items())
    )
    assert not failed, msg
