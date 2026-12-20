# ----------------------------------------------------------------------
# Collection test utilities
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from pathlib import Path
from typing import Any, cast

# Third-party modules
import orjson
import pytest
from mongoengine import Document

# NOC modules
from noc.core.collection.config import get_collection_config


class CollectionTestHelper[ModelT: Document]:
    COLLECTIONS = "collections"

    def __init__(self, model: type[ModelT]) -> None:
        self.model = model
        self.collection = get_collection_config(model).name
        self.cache: dict[str, ModelT] | None = None
        self._params: list[str] = []

    def _iter_params(self) -> list[str]:
        return [
            str(root / f)
            for root, _, files in (Path(self.COLLECTIONS) / self.collection).walk()
            for f in files
            if f.endswith(".json")
        ]

    def get_fixture_params(self) -> list[str]:
        if not self._params:
            self._params = sorted(self._iter_params())
        return self._params

    @classmethod
    def fixture_id(cls, path):
        return "/".join(Path(path).parts[2:])

    def get_object(self, path: str) -> ModelT:
        with Path(path).open() as f:
            data = orjson.loads(f.read())
        if self.cache is None:
            # Fill cache
            self.cache = {str(cast("Any", o).uuid): o for o in self.model.objects.all()}
        try:
            return self.cache[data["uuid"]]
        except KeyError:
            msg = f"Failed to get object. Pair {data['uuid']}/'{data['name']}' is not unique"
            pytest.fail(msg)

    def teardown(self):
        self.cache = None
        self._params = []
