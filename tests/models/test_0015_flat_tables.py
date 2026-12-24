# ----------------------------------------------------------------------
# Test flat Postgres table names
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------
"""
Flat table names.

Every Django model table uses the model class name in lower case,
without the legacy app prefix (for example, ``managedobject`` instead
of the prefixed name). The first test checks the live models; the
second one greps the code base for leftover references to the legacy
prefixed table names (see migration 0733_rename_tables).
"""

# Python modules
import importlib
import re
from pathlib import Path

# Third-party modules
from django.db.models import Model

# NOC modules
import noc
from noc.models import models_by_id

_SRC = Path(noc.__file__).parent

# M2M through tables keep their legacy prefixed names (decision B:
# M2M relations are planned for removal from the schema). They are
# pinned with an explicit db_table on the M2M fields, because Django
# derives the through table from the model's db_table.
_EXEMPT_TABLES = {
    "auth_user_groups",
    "dns_dnszoneprofile_masters",
    "dns_dnszoneprofile_slaves",
    "main_permission_groups",
    "main_permission_users",
    "peer_as_administrative_contacts",
    "peer_as_maintainers",
    "peer_as_routes_maintainers",
    "peer_as_tech_contacts",
    "peer_maintainer_admins",
}

# Files where the legacy names appear as parameter or dictionary key
# names (for example, an IP address argument), not as table references.
_EXEMPT_FILES = {
    "commands/network-scan.py",
    "core/models/valuetype.py",
    "core/purgatorium.py",
    "core/service/stormprotection.py",
    "services/syslogcollector/service.py",
    "services/trapcollector/service.py",
}


def _legacy_names() -> dict[str, str]:
    mod = importlib.import_module("noc.migrations.0733_rename_tables")
    return mod.Migration.RENAMES


def test_flat_db_table(database) -> None:
    """Every Django model table is named after its class, no prefix."""
    djs = [c for c in models_by_id().values() if issubclass(c, Model)]
    assert djs
    bad = [(c.__name__, c._meta.db_table) for c in djs if c._meta.db_table != c.__name__.lower()]
    assert not bad, bad


def test_m2m_through_tables_pinned(database) -> None:
    """
    Every M2M field without an explicit through model pins its through
    table name.

    Django derives the through table from the model's ``db_table``
    (``<db_table>_<field>``), so an unpinned M2M on a flat-named model
    would silently point at a table that does not exist.
    """
    bad = [
        f"{model.__name__}.{field.name}"
        for model in models_by_id().values()
        if issubclass(model, Model)
        for field in model._meta.local_many_to_many
        # An explicit through model manages its own table name; only
        # auto-created throughs derive the name from the model's db_table.
        if field.remote_field.through._meta.auto_created is not None
        if not field.db_table
    ]
    assert not bad, bad


def test_no_legacy_table_names_in_code() -> None:
    """No code references the legacy prefixed table names."""
    names = _legacy_names()
    patterns = {old: re.compile(r"\b" + re.escape(old) + r"\b") for old in names}
    hits: list[str] = []
    roots = [
        (_SRC, ("migrations", "adapters")),
        (_SRC.parent.parent / "tests", ()),
    ]
    for root, skip_parts in roots:
        for path in sorted(root.rglob("*.py")):
            rel = path.relative_to(root).as_posix()
            if any(part in path.parts for part in skip_parts):
                continue
            if rel in _EXEMPT_FILES or f"noc/{rel}" in _EXEMPT_FILES:
                continue
            text = path.read_text(errors="ignore")
            for old, pat in patterns.items():
                if pat.search(text):
                    hits.append(f"{path}: {old}")
    assert not hits, hits
