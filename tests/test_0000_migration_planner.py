# ----------------------------------------------------------------------
# Migration planner tests
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import logging
import sys
from pathlib import Path

# Third-party modules
import pytest

# NOC modules
from noc.config import config
from noc.core.migration.base import migration_loader
from noc.core.migration.runner import MigrationRunner
from noc.models import _MODELS, get_model, is_document, load_models

GOLDEN = Path(__file__).parent / "data" / "migration_golden_order.txt"


def _catalog_names() -> list[str]:
    """
    Expected flat catalog order.

    Custom files shadow repository ones by exact file name.
    """
    custom_path = Path(config.path.custom_path) if config.path.custom_path else None
    catalog: dict[str, str] = {}
    for path in config.get_customized_paths("migrations", prefer_custom=False):
        root = Path(path)
        is_custom = custom_path is not None and root.is_relative_to(custom_path)
        if not root.is_absolute() and not is_custom:
            root = config.noc_base / root
        if not root.is_dir():
            continue
        for p in sorted(root.glob("*.py")):
            if p.name == "__init__.py":
                continue
            if not is_custom or p.name not in catalog:
                catalog[p.name] = p.stem
    return sorted(catalog.values())


def _repo_stems() -> list[str]:
    """Stems of the repository migrations catalog."""
    root = Path(config.noc_base, "migrations")
    return sorted(p.stem for p in root.glob("0*.py"))


def test_migration_plan() -> None:
    """Plan is the sorted flat catalog (with custom shadowing)."""
    plan = list(MigrationRunner.iter_plan())
    plan_names = [migration.get_name() for migration in plan]
    assert plan_names == sorted(plan_names), "Plan is not in catalog order"
    assert len(plan_names) == len(set(plan_names)), "Plan contains duplicates"
    assert plan_names == _catalog_names(), "Plan does not match the flat catalog"
    assert list(migration_loader) == plan_names


def test_flat_numbering() -> None:
    """Repository migrations are numbered 1..N with no gaps."""
    stems = _repo_stems()
    numbers = [int(stem[:4]) for stem in stems]
    assert numbers == list(range(1, len(stems) + 1)), "Numbering has gaps or duplicates"
    assert max(numbers) < 9000, "Repository numbering must stay below 9000"


def test_golden_equivalence() -> None:
    """Each flat position keeps the old migration (by alias)."""
    if config.path.custom_path:
        pytest.skip("Golden equivalence test supports repository catalog only")
    golden = GOLDEN.read_text().splitlines()
    plan = list(MigrationRunner.iter_plan())
    assert len(plan) == len(golden), (
        f"Plan size {len(plan)} does not match golden size {len(golden)}"
    )
    for position, (migration, old_name) in enumerate(zip(plan, golden), start=1):
        assert old_name in (migration.aliases or []), (
            f"Position {position}: {migration.get_name()} does not alias {old_name}"
        )


def test_check_numbering(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    """Numbering convention violations produce warnings."""
    repo_migrations = tmp_path / "repo" / "migrations"
    custom_migrations = tmp_path / "custom" / "migrations"
    repo_migrations.mkdir(parents=True)
    custom_migrations.mkdir(parents=True)
    (repo_migrations / "0001_initial.py").write_text("")
    (repo_migrations / "9001_repo_bad.py").write_text("")
    (custom_migrations / "0001_initial.py").write_text("")  # shadow: no warning
    (custom_migrations / "8000_orphan.py").write_text("")  # sub-9000, no shadow
    (custom_migrations / "9002_site.py").write_text("")
    monkeypatch.setattr(config, "noc_base", tmp_path / "repo")
    monkeypatch.setattr(config.path, "custom_path", str(tmp_path / "custom"))
    caplog.set_level(logging.WARNING, logger="migration")
    MigrationRunner.check_numbering()
    warnings = [
        record.getMessage() for record in caplog.records if record.levelno == logging.WARNING
    ]
    assert any("9001_repo_bad" in w for w in warnings), "repo 9000+ not warned"
    assert any("8000_orphan" in w for w in warnings), "custom sub-9000 orphan not warned"
    assert not any("0001_initial" in w or "9002_site" in w for w in warnings)


def test_partial_history() -> None:
    """A history with the first k old migrations applied skips exactly k."""
    golden = GOLDEN.read_text().splitlines()
    plan = list(MigrationRunner.iter_plan())
    plan_names = [migration.get_name() for migration in plan]
    for k in (0, 1, 10, len(golden) - 1, len(golden)):
        applied = set(golden[:k])
        pending = [migration for migration in plan if not migration.is_applied(applied)]
        assert [m.get_name() for m in pending] == plan_names[k:], f"Mismatch at k={k}"


ALWAYS_FLAT_COLLECTIONS: frozenset[str] = frozenset(
    {
        "addressprofiles",
        "agentprofiles",
        "agents",
        "alarmjobs",
        "alarmrules",
        "allocationgroups",
        "apikeys",
        "apitokens",
        "asprofiles",
        "avatars",
        "biosegtrials",
        "capsprofiles",
        "channels",
        "chpolicies",
        "confdbqueries",
        "configurationparams",
        "configurationscopes",
        "configuredmaps",
        # Auto-named: main/models/crontab.py has a "collections" typo in meta,
        # so mongoengine derives the name from the class.
        "cron_tab",
        "cpeprofiles",
        "cpes",
        "cpestatuses",
        "datastreamconfigs",
        "discoveredobjects",
        "endpoints",
        "escalationprofiles",
        "escalations",
        "extstorages",
        "facades",
        "glyphs",
        "handlers",
        "ifdescpatterns",
        "imagestore",
        "interfacevalidationpolicies",
        "jobs",
        "l2domainprofiles",
        "l2domains",
        "labels",
        "macblacklist",
        "measurementunits",
        "messageroutes",
        "metricactions",
        "metricrules",
        "metricstream",
        "modeltemplates",
        "objectdiagnosticconfigs",
        "objectdiscoveryrules",
        "objectvalidationpolicies",
        "prefixprofiles",
        "protocols",
        "pyrules",
        "quiz",
        "reactionrules",
        "resourcegroups",
        "resourcepools",
        "scales",
        "sensorprofiles",
        "sensors",
        "serviceinstances",
        "specs",
        "states",
        "techdomains",
        "technologies",
        "templates",
        "thresholdprofiles",
        "transitions",
        "vlanfilters",
        "vlanprofiles",
        "vlans",
        "vlantemplates",
        "vpnprofiles",
        "vpns",
        "wfmigrations",
        "workflows",
    }
)


def test_model_collection_renames_covered() -> None:
    """Every model collection rename must be covered by a rename migration.

    A model whose collection used to carry the legacy "noc." prefix must have
    a RENAMES entry in one of the *_rename_collections migrations mapping the
    old name to the current one. Collections that were never prefixed are
    listed in ALWAYS_FLAT_COLLECTIONS.
    """
    new_names: set[str] = set()
    for migration in MigrationRunner.iter_plan():
        module = sys.modules[migration.__class__.__module__]
        renames = getattr(module, "RENAMES", None)
        if not isinstance(renames, dict):
            continue
        migration_name = migration.get_name()
        for old, new in renames.items():
            assert old.startswith("noc."), f"{migration_name}: old name {old!r} is not prefixed"
            assert not new.startswith("noc."), (
                f"{migration_name}: new name {new!r} is still prefixed"
            )
            new_names.add(new)

    load_models()
    for alias in _MODELS:
        model = get_model(alias)
        if not is_document(model):
            continue
        collection = model._meta["collection"]
        assert not collection.startswith("noc."), (
            f"{alias}: collection {collection!r} still uses the legacy prefix"
        )
        if collection in new_names:
            continue
        assert collection in ALWAYS_FLAT_COLLECTIONS, (
            f"{alias}: collection {collection!r} was renamed but no *_rename_collections "
            f"migration maps to it. Add a RENAMES entry, or list it in "
            f"ALWAYS_FLAT_COLLECTIONS if it was never prefixed."
        )
