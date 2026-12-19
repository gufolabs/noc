# ----------------------------------------------------------------------
# test BI dictionaries
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from typing import cast

# Third-party modules
import pytest

# NOC modules
from noc.core.bi.dictionaries.loader import loader
from noc.core.clickhouse.model import DictionaryModel


@pytest.fixture(params=list(loader.iter_classes()))
def dictionary(request: pytest.FixtureRequest) -> type[DictionaryModel]:
    cls = loader[request.param]
    assert cls is not None
    return cast("type[DictionaryModel]", cls)


def test_dictionary_meta(dictionary: type[DictionaryModel]) -> None:
    assert hasattr(dictionary, "_meta")


def test_dictionary_name(dictionary: type[DictionaryModel]) -> None:
    assert getattr(dictionary, "_meta").name  # noqa: B009


def test_dictionary_layout(dictionary: type[DictionaryModel]) -> None:
    assert getattr(dictionary, "_meta").layout  # noqa: B009


def test_config(dictionary: type[DictionaryModel]) -> None:
    # @todo: Check result
    assert dictionary.get_config()
