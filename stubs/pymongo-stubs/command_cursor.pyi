# Python modules
from collections.abc import Iterator
from typing import Any, Dict

class CommandCursor:
    def __iter__(self) -> Iterator[dict[str, Any]]: ...
    def __next__(self) -> dict[str, Any]: ...

__all__ = ["CommandCursor"]
