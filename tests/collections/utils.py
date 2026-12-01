# ----------------------------------------------------------------------
# Collection test utilities
# ----------------------------------------------------------------------
# Copyright (C) 2007-2020 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import os

# Third-party modules
import orjson
import pytest


class CollectionTestHelper(object):
    COLLECTIONS = "collections"

    def __init__(self, model) -> None:
        self.model = model
        self.collection = model._meta["json_collection"]
        self.cache = None
        self._params = []

    def _iter_params(self):
        for root, _, files in os.walk(os.path.join(self.COLLECTIONS, self.collection)):
            for f in files:
                if not f.endswith(".json"):
                    continue
                yield os.path.join(root, f)

    def get_fixture_params(self):
        if not self._params:
            self._params = sorted(self._iter_params())
        return self._params

    @classmethod
    def fixture_id(cls, path):
        return os.path.join(*path.split(os.path.sep)[2:])

    def get_object(self, path):
        with open(path) as f:
            data = orjson.loads(f.read())
        if self.cache is None:
            # Fill cache
            self.cache = {str(o.uuid): o for o in self.model.objects.all()}
        try:
            return self.cache[data["uuid"]]
        except KeyError:
            pytest.fail(
                "Failed to get object. Pair %s/'%s' is not unique" % (data["uuid"], data["name"])
            )

    def teardown(self):
        self.cache = None
        self._params = []
