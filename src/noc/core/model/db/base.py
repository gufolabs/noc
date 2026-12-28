# ----------------------------------------------------------------------
# Autocommit pg database wrapper
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
import orjson
import psycopg
from django.db.backends.postgresql.base import DatabaseWrapper as PGDatabaseWrapper
from django.db.backends.postgresql.operations import DatabaseOperations as PGDatabaseOperations
from django.db.backends.postgresql.psycopg_any import Jsonb

from .monitor import SpanCursor


class DatabaseOperations(PGDatabaseOperations):
    def adapt_json_value(self, value, encoder) -> Jsonb:
        def dumps(obj):
            return orjson.dumps(obj).decode()

        return Jsonb(value, dumps=dumps)


class DatabaseWrapper(PGDatabaseWrapper):
    ops_class = DatabaseOperations
    Database = psycopg

    def _savepoint_allowed(self) -> bool:
        return False

    def get_new_connection(self, conn_params):
        """
        Return raw psycopg3 connection. Do not mess with django setup phase
        Returns:
            Result of return raw psycopg connection. do not mess with django setup phase.
        """

        def _resolve_deferred(name: str) -> None:
            cp = conn_params.get(name)
            if cp and callable(cp):
                conn_params[name] = cp()

        # Django's get_connection_params() already sets cursor_factory
        # (psycopg Cursor); force-assign our instrumentation cursor.
        conn_params["cursor_factory"] = SpanCursor
        conn_params.setdefault("autocommit", True)
        _resolve_deferred("host")
        _resolve_deferred("port")
        return super().get_new_connection(conn_params)

    def init_connection_state(self) -> None:
        """
        Enable autocommit mode. Do not mess with django setup phase
        Returns:
            Returned value.
        """
        self.connection.autocommit = True

    def _set_isolation_level(self, level) -> None:
        pass

    def _set_autocommit(self, autocommit) -> None:
        pass
