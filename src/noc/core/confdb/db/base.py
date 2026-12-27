# ----------------------------------------------------------------------
# ConfDB
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
# from ..syntax import SYNTAX
from .marshall.base import marshaller_loader
from .node import Node


class ConfDB:
    def __init__(self) -> None:
        self.db = Node(None)

    def insert(self, tokens) -> None:
        """Put tokens to database

        Args:
            tokens: tuple of tokens
        """
        self.db.insert(tokens)

    def insert_bulk(self, iter) -> None:
        """Put tokens from iterator

        Args:
            iter: iterator
        """
        for tokens in iter:
            self.insert(tokens)

    def marshall(self, marshaller: str = "tree"):
        mcls = marshaller_loader.get(marshaller)
        assert mcls is not None
        return mcls.marshall(self.db)

    def unmarshall(self, data, marshaller) -> None:
        mcls = marshaller_loader.get(marshaller)
        assert mcls is not None
        self.db = mcls.unmarshall(data)
