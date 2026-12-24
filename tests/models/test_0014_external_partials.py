# ----------------------------------------------------------------------
# Test out-of-package imports of noc.models.partials / noc.models.types
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------
"""
External consumers of the partials/ and types/ subpackages.

Shared substructure names (embedded documents, enums, dataclasses,
value objects, utility functions) that have no single owning model
module keep their ``noc.models.partials.<stem>`` /
``noc.models.types.<stem>`` paths as the canonical public API. This
test guards that every out-of-package reference still resolves, so
that a rename inside the subpackages cannot silently break a
consumer.
"""

# Python modules
import ast
import importlib
from pathlib import Path

# NOC modules
import noc

_SRC = Path(noc.__file__).parent


def _external_refs() -> list[tuple[str, str]]:
    """Collect (module, name) pairs from outside noc.models."""
    refs: list[tuple[str, str]] = []
    roots = [
        (_SRC, f"{_SRC / 'models'}"),
        (_SRC.parent.parent / "tests", None),
    ]
    for root, skip in roots:
        for path in sorted(root.rglob("*.py")):
            if skip and path.parent == skip:
                continue
            if path.name == "__init__.py" or "__pycache__" in path.parts:
                continue
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if (
                    isinstance(node, ast.ImportFrom)
                    and node.module
                    and node.module.startswith(("noc.models.partials.", "noc.models.types."))
                    and node.level == 0
                ):
                    refs.extend(
                        (node.module, alias.name) for alias in node.names if alias.name != "*"
                    )
    return refs


def test_external_partials_types_refs_resolve() -> None:
    """Every out-of-package partials/types import resolves at runtime."""
    refs = _external_refs()
    # The API surface is non-empty: the audit of 3.6 found 31 refs
    assert refs, "No external partials/types references found (audit drift?)"
    for module, name in refs:
        mod = importlib.import_module(module)
        assert hasattr(mod, name), f"{module}.{name} does not exist"
