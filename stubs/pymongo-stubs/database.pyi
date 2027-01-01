# Python modules
from typing import Any

# Third-party modules
from pymongo.collection import Collection

class Database:
    name: str
    def command(self, command: Any) -> Any: ...
    def __getattr__(self, key: str) -> Collection: ...
    def __getitem__(self, key: str) -> Collection: ...
