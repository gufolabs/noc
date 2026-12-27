#!./bin/python
# ----------------------------------------------------------------------
# SAE service
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import contextlib
import threading

# Third-party modules
from psycopg import conninfo as pg_conninfo
from psycopg_pool import ConnectionPool

# NOC modules
from noc.config import config
from noc.core.service.base import BaseService
from noc.models.pool import Pool


class SAEService(BaseService):
    name = "sae"
    # Some activator pools may be unavailable
    # while SAE remains healthy
    require_dcs_health = False
    use_mongo = True

    def __init__(self) -> None:
        super().__init__()
        self.pool_cache = {}
        self.activators = {}
        self.pg_pool = None
        self.pg_pool_ready = threading.Event()

    def load_pools(self) -> None:
        self.logger.info("Loading pools")
        for p in Pool.objects.all():
            self.pool_cache[str(p.id)] = p.name

    async def on_activate(self) -> None:
        self.load_pools()
        args = config.pg_connection_args
        self.pg_pool = ConnectionPool(
            pg_conninfo.make_conninfo(
                host=args["host"],
                port=args["port"],
                dbname=args["database"],
                user=args["user"],
                password=args["password"],
            ),
            min_size=1,
            max_size=config.sae.db_threads,
            kwargs={"autocommit": True},
        )
        self.pg_pool_ready.set()

    async def on_deactivate(self) -> None:
        if self.pg_pool is not None:
            self.pg_pool.close()
            self.pg_pool = None
        await super().on_deactivate()

    def get_pool_name(self, pool_id):
        """
        Returns pool name by id
        """
        return self.pool_cache.get(str(pool_id))

    @contextlib.contextmanager
    def get_pg_connect(self):
        self.pg_pool_ready.wait()
        pool = self.pg_pool
        if pool is None:
            msg = "PG pool is not initialized"
            raise RuntimeError(msg)
        connect = pool.getconn()
        if not connect.autocommit:
            connect.autocommit = True
        try:
            yield connect
        finally:
            pool.putconn(connect)
