# ----------------------------------------------------------------------
#  BaseLock
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from abc import ABC, abstractmethod
from collections.abc import Iterable
from contextvars import ContextVar

DEFAULT_TTL = 60.0

locked_items: ContextVar[set[str] | None] = ContextVar("locked_items", default=None)


class BaseLock(ABC):
    """
    Abstract Base Locking primitive.
    Allows exclusive access to all requested items within category.

    Example
    -------
    ```
    lock = BaseLock("test", "test:12")
    with lock.acquire(["obj1", "obj2"]):
        ...
    ```
    """

    def __init__(self, category: str, owner: str, ttl: float | None = None) -> None:
        """
        Args:
            category: Lock category name
            owner: Lock owner id
            ttl: Default lock ttl in seconds
        """
        self.category = category
        self.owner = owner
        self.ttl = ttl or DEFAULT_TTL

    def acquire(self, items: Iterable[str], ttl: float | None = None) -> Token:
        """
        Acquire lock context manager.

        Example:

        ```
        with lock.acquire(["obj1", "ob2"]):
            ...
        ```
        Nested locks are not allowed. Attempting to acquire lock under the existing
        lock will raise RuntimeError
        """
        return Token(self, items, ttl=ttl)

    @abstractmethod
    def acquire_by_items(self, items: list[str], ttl: float | None = None) -> str:
        """
        Acquire lock by list of items
        """

    @abstractmethod
    def release_by_lock_id(self, lock_id: str) -> None:
        """
        Release lock by id
        """


class Token:
    """
    Active lock context manager
    """

    def __init__(self, lock: BaseLock, items: Iterable[str], ttl: float | None = None) -> None:
        self.lock = lock
        self.items = list(items)
        self.ttl = ttl
        self.lock_id: str | None = None

    def __enter__(self) -> None:
        if locked_items.get() is not None:
            msg = "Attempting use of nested locks"
            raise RuntimeError(msg)
        self.lock_id = self.lock.acquire_by_items(self.items, ttl=self.ttl)
        locked_items.set(set(self.items))

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        if self.lock_id:
            self.lock.release_by_lock_id(self.lock_id)
        locked_items.set(None)

    async def __aenter__(self) -> None:
        if locked_items.get() is not None:
            msg = "Attempting use of nested locks"
            raise RuntimeError(msg)
        self.lock_id = await self.lock.acquire_by_items(self.items, ttl=self.ttl)
        locked_items.set(set(self.items))

    async def __aexit__(self, exc_type, exc_val, exc_tb) -> None:
        if self.lock_id:
            await self.lock.release_by_lock_id(self.lock_id)
        locked_items.set(None)


def get_locked_items() -> set[str]:
    """
    Get a list of currently locked items
    """
    r = locked_items.get()
    if r is None:
        return set()
    return r
