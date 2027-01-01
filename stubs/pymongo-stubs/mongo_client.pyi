# Python modules
from typing import Optional

# Third-party modules
from pymongo.database import Database

class MongoClient:
    def __init__(
        self,
        host: str | None = ...,
        port: int = ...,
        document_class: object = ...,
        tz_aware: object | None = ...,
        connect: object | None = ...,
        type_registry: object | None = ...,
        **kwargs: object
    ) -> None: ...
    def __getitem__(self, key: str) -> Database: ...
    def __getattr__(self, key: str) -> Database: ...
    def get_database(self) -> Database: ...
    def get_default_database(self) -> Database: ...
    admin: Database
