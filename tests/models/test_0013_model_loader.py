# ----------------------------------------------------------------------
# Test ModelLoader guard, stem conventions and custom shadowing
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------
"""
Model loader contract tests.

Covers the self-populating registry machinery:

- the one-model-per-module guard (single model passes, two raise);
- the flat file naming convention: module stem == ``cls.lower()``
  with ``_STEM_EXCEPTIONS`` as the exact deviation set;
- per-stem custom shadowing through the flat ``noc.custom.models``
  package (a custom stem shadows the core stem, unknown custom
  stems are additive).
"""

# Python modules
import importlib
import sys
from collections.abc import Generator
from contextlib import contextmanager
from pathlib import Path
from typing import Any, cast

# Third-party modules
import pytest

# NOC modules
import noc.config
from noc.core.importer import NOCImportRouter
from noc.core.model.loaders.base import ModelLoader
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.models import _STEM_EXCEPTIONS, models_by_id

# Synthetic module header shared by the guard and custom tests
_IMPORTS = (
    "from mongoengine.document import Document\n"
    "from mongoengine.fields import StringField\n"
    "from noc.core.model.mixins.model_id.base import ModelIdMixin\n\n"
)

_MODEL_TPL = """class {name}(ModelIdMixin, Document):
    meta = {{"collection": "{coll}", "strict": False, "auto_create_index": False}}
    _model_id = "test.{name}"
    name = StringField()
"""


def _model_source(models: tuple[str, ...], prefix: str = "test") -> str:
    """Render a synthetic model module with the given model names."""
    return (
        _IMPORTS
        + "\n\n".join(_MODEL_TPL.format(name=n, coll=f"{n.lower()}") for n in models)
        + "\n"
    )


@contextmanager
def _make_pkg(tmp_path: Path, modules: dict[str, str]) -> Generator[Path, Any]:
    """Create a synthetic top-level package with the given modules."""
    pkg = tmp_path / "test_model_guard_pkg"
    pkg.mkdir()
    (pkg / "__init__.py").write_text("", encoding="utf-8")
    for stem, source in modules.items():
        (pkg / f"{stem}.py").write_text(source, encoding="utf-8")
    sys.path.insert(0, str(tmp_path))
    try:
        yield pkg
    finally:
        sys.path.remove(str(tmp_path))
        for mod in [m for m in sys.modules if m.startswith("test_model_guard_pkg")]:
            del sys.modules[mod]


def test_guard_accepts_single_model(tmp_path: Path) -> None:
    """A module with exactly one model is loaded."""
    with _make_pkg(tmp_path, {"goodmodel": _model_source(("GoodModel",))}):
        loader = ModelLoader(bases=["test_model_guard_pkg"])
        model = loader.get("goodmodel")
        assert model is not None
        assert model.__name__ == "GoodModel"


def test_guard_rejects_two_models(tmp_path: Path) -> None:
    """A module with two models raises RuntimeError naming the stem."""
    with _make_pkg(
        tmp_path,
        {"badmodel": _model_source(("BadModelA", "BadModelB"))},
    ):
        loader = ModelLoader(bases=["test_model_guard_pkg"])
        with pytest.raises(RuntimeError, match="badmodel"):
            list(loader.values())


def test_registry_stem_convention() -> None:
    """Module stem == cls.lower() for every registry model."""
    for model_id, model in models_by_id().items():
        module = model.__module__
        if not module.startswith("noc.models."):
            continue  # BI dashboard models (static _EXTRA_MODELS)
        stem = module.rsplit(".", 1)[1]
        expected = _STEM_EXCEPTIONS.get(model_id, model.__name__.lower())
        assert stem == expected, f"{model_id}: module stem {stem!r} != {expected!r}"


def test_stem_exceptions_exact() -> None:
    """Every _STEM_EXCEPTIONS entry is a genuine deviation."""
    for model_id, stem in _STEM_EXCEPTIONS.items():
        model = models_by_id()[model_id]
        # The entry is only meaningful if the default rule differs
        assert model.__name__.lower() != stem, f"{model_id}: exception is a no-op"
        # And it matches the actual module stem
        assert model.__module__.rsplit(".", 1)[1] == stem


@pytest.fixture
def custom_path(tmp_path: Path) -> Generator[Path, Any]:
    """Enable a temporary noc.custom root for the duration of the test."""
    router = next(f for f in sys.meta_path if isinstance(f, NOCImportRouter))
    assert callable(router.set_custom_path)
    original = noc.config.config.path.custom_path
    custom = tmp_path / "custom"
    (custom / "models").mkdir(parents=True)
    (custom / "models" / "__init__.py").write_text("", encoding="utf-8")
    (custom / "models" / "tag.py").write_text(
        _IMPORTS
        + "class CustomTag(ModelIdMixin, Document):\n"
        + '    meta = {"collection": "customtagtest", '
        '"strict": False, "auto_create_index": False}\n'
        '    _model_id = "main.Tag"\n'
        "    name = StringField()\n",
        encoding="utf-8",
    )
    (custom / "models" / "zztestcustom.py").write_text(
        _model_source(("ZZTestCustom",)),
        encoding="utf-8",
    )
    router.set_custom_path(str(custom))
    try:
        yield custom
    finally:
        router.set_custom_path(original)
        for mod in [m for m in sys.modules if m.startswith("noc.custom")]:
            del sys.modules[mod]
        if "noc.custom.models" in sys.modules:
            importlib.reload(sys.modules["noc.custom.models"])


def _custom_loader() -> ModelLoader:
    """Build a fresh loader with the current customized bases."""
    return ModelLoader(
        bases=[
            *noc.config.config.iter_customized_bases("noc.models", prefer_custom=True),
            "noc.models.partials",
        ]
    )


def test_custom_shadow_stem(custom_path: Path) -> None:
    """A custom stem shadows the core stem in loader resolution."""
    loader = _custom_loader()
    assert "tag" in loader.keys()
    shadow = loader.get("tag")
    assert shadow is not None
    assert shadow.__module__ == "noc.custom.models.tag"
    assert cast("type[ModelIdMixin]", shadow).get_model_id() == "main.Tag"


def test_custom_additive_stem(custom_path: Path) -> None:
    """Unknown custom stems join the loader keys additively."""
    loader = _custom_loader()
    keys = set(loader.keys())
    assert "zztestcustom" in keys
    # Core stems are still present
    assert "managedobject" in keys
    additive = loader.get("zztestcustom")
    assert additive is not None
    assert additive.__module__ == "noc.custom.models.zztestcustom"


def test_custom_guard_applies(custom_path: Path) -> None:
    """The one-model guard also covers custom model modules."""
    (custom_path / "models" / "badcustom.py").write_text(
        _model_source(("BadCustomA", "BadCustomB")),
        encoding="utf-8",
    )
    loader = _custom_loader()
    with pytest.raises(RuntimeError, match="badcustom"):
        list(loader.values())
