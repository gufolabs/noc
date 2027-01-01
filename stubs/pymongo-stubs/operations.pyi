# Python modules
from typing import Any, Dict, List, Optional, Tuple, TypeAlias, Union

# Third-party modules
from pymongo.collation import Collation

_Hint: TypeAlias = str | list[tuple[str, int]]

class InsertOne:
    def __init__(self, document: Any) -> None: ...

class DeleteOne:
    def __init__(
        self,
        filter: dict[str, Any],
        collation: Collation | None = ...,
        hint: _Hint | None = ...,
    ) -> None: ...

class DeleteMany:
    def __init__(
        self,
        filter: dict[str, Any],
        collation: Collation | None = ...,
        hint: _Hint | None = ...,
    ) -> None: ...

class ReplaceOne:
    def __init__(
        self,
        filter: dict[str, Any],
        replacement: Any,
        upsert: bool = ...,
        collation: Collation | None = ...,
        hint: _Hint | None = ...,
    ) -> None: ...

class UpdateOne:
    def __init__(
        self,
        filter: dict[str, Any],
        update: dict[str, Any],
        upsert: bool = ...,
        collation: Collation | None = ...,
        array_filters: list[dict[str, Any]] = ...,
        hint: _Hint | None = ...,
    ) -> None: ...

class UpdateMany:
    def __init__(
        self,
        filter: dict[str, Any],
        update: dict[str, Any],
        upsert: bool = ...,
        collation: Collation | None = ...,
        array_filters: list[dict[str, Any]] = ...,
        hint: _Hint | None = ...,
    ) -> None: ...

class IndexModel:
    def __init__(
        self,
        keys: _Hint,
        **kwargs: Any,
    ) -> None: ...
