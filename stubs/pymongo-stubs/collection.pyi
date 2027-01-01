# Python modules
from collections.abc import Iterable, Mapping, Sequence
from typing import Any, Dict, List, Literal, Optional, Tuple, Union

# Third-party modules
from bson.codec_options import CodecOptions
from pymongo.bulk import BulkOperationBuilder
from pymongo.change_stream import CollectionChangeStream
from pymongo.client_session import ClientSession
from pymongo.collation import Collation
from pymongo.command_cursor import CommandCursor
from pymongo.common import BaseObject
from pymongo.cursor import Cursor, CursorType, RawBatchCursor
from pymongo.database import Database
from pymongo.operations import (
    DeleteMany,
    DeleteOne,
    IndexModel,
    InsertOne,
    ReplaceOne,
    UpdateMany,
    UpdateOne,
)
from pymongo.read_concern import ReadConcern
from pymongo.read_preferences import ReadPreference, _ServerMode
from pymongo.results import (
    BulkWriteResult,
    DeleteResult,
    InsertManyResult,
    InsertOneResult,
    UpdateResult,
)
from pymongo.write_concern import WriteConcern
from typing_extensions import TypedDict

class ReturnDocument:
    BEFORE: Literal[False] = False
    AFTER: Literal[True] = True

class _ResumeToken(TypedDict):
    _data: str

class Collection(BaseObject):
    @property
    def full_name(self) -> str: ...
    @property
    def name(self) -> str: ...
    @property
    def database(self) -> Database: ...
    def with_options(
        self,
        codec_options: CodecOptions | None = ...,
        read_preference: _ServerMode | None = ...,
        write_concern: WriteConcern | None = ...,
        read_concern: ReadConcern | None = ...,
    ) -> Collection: ...
    def bulk_write(
        self,
        requests: Sequence[
            InsertOne | UpdateOne | UpdateMany | ReplaceOne | DeleteOne | DeleteMany
        ],
        ordered: bool = ...,
        bypass_document_validation: bool = ...,
        session: ClientSession | None = ...,
    ) -> BulkWriteResult: ...
    def insert_one(
        self,
        document: Mapping[str, Any],
        bypass_document_validation: bool = ...,
        session: ClientSession | None = ...,
    ) -> InsertOneResult: ...
    def insert_many(
        self,
        documents: Iterable[Mapping[str, Any]],
        ordered: bool = ...,
        bypass_document_validation: bool = ...,
        session: ClientSession | None = ...,
    ) -> InsertManyResult: ...
    def replace_one(
        self,
        filter: Mapping[str, Any],
        replacement: Mapping[str, Any],
        bypass_document_validation: bool = ...,
        collation: Collation | None = ...,
        hint: Any | None = ...,
        session: ClientSession | None = ...,
    ) -> UpdateResult: ...
    def update_one(
        self,
        filter: Mapping[str, Any],
        update: Mapping[str, Any],
        upsert: bool = ...,
        bypass_document_validation: bool = ...,
        collation: Collation | None = ...,
        array_filters: Sequence[Mapping[str, Any]] | None = ...,
        session: ClientSession | None = ...,
    ) -> UpdateResult: ...
    def update_many(
        self,
        filter: Mapping[str, Any],
        update: Mapping[str, Any],
        upsert: bool = ...,
        array_filters: Sequence[Mapping[str, Any]] | None = ...,
        bypass_document_validation: bool = ...,
        collation: Collation | None = ...,
        hint: Any | None = ...,
        session: ClientSession | None = ...,
    ) -> UpdateResult: ...
    def delete_one(
        self,
        filter: Mapping[str, Any],
        collation: Collation | None = ...,
        hint: Any | None = ...,
        session: ClientSession | None = ...,
    ) -> DeleteResult: ...
    def delete_many(
        self,
        filter: Mapping[str, Any],
        collation: Collation | None = ...,
        hint: Any | None = ...,
        session: ClientSession | None = ...,
    ) -> DeleteResult: ...
    def aggregate(
        self,
        pipeline: Sequence[Mapping[str, Any]],
        session: ClientSession | None = ...,
        allowDiskUse: bool = ...,
        maxTimeMS: int = ...,
        batchSize: int = ...,
        collation: Collation | None = ...,
        useCursor: bool = ...,
        hint: Mapping[str, int] | None = ...,
    ) -> CommandCursor: ...
    def aggregate_raw_batches(
        self,
        pipeline: Sequence[Mapping[str, Any]],
        session: ClientSession | None = ...,
        allowDiskUse: bool = ...,
        maxTimeMS: int = ...,
        batchSize: int = ...,
        collation: Collation | None = ...,
        useCursor: bool = ...,
        hint: Mapping[str, int] | None = ...,
    ) -> RawBatchCursor: ...
    def watch(
        self,
        pipeline: Sequence[Mapping[str, Any]] | None = ...,
        full_document: Literal["updateLookup"] | None = ...,
        resume_after: _ResumeToken | None = ...,
        max_await_time_ms: int | None = ...,
        batch_size: int | None = ...,
        collation: Collation | None = ...,
        session: ClientSession | None = ...,
        start_after: _ResumeToken | None = ...,
    ) -> CollectionChangeStream: ...
    def find(
        self,
        filter: Mapping[str, Any] | None = ...,
        projection: Mapping[str, Any] | None = ...,
        skip: int = ...,
        limit: int = ...,
        no_cursor_timeout: bool = ...,
        cursor_type: CursorType = ...,
        sort: Sequence[tuple[str, int | Mapping[str, str]]] = ...,
        allow_partial_results: bool = ...,
        oplog_replay: bool = ...,
        modifiers: Mapping[str, Any] = ...,
        batch_size: int = ...,
        manipulate: bool = ...,
        collation: Collation | None = ...,
        hint: Mapping[str, int] | None = ...,
        max_scan: int | None = ...,
        max_time_ms: int | None = ...,
        max: Sequence[tuple[str, int]] | None = ...,
        min: Sequence[tuple[str, int]] | None = ...,
        return_key: bool = ...,
        show_record_id: bool = ...,
        snapshot: bool = ...,
        comment: str | None = ...,
        session: ClientSession | None = ...,
    ) -> Cursor: ...
    def find_raw_batches(
        self,
        filter: Mapping[str, Any] | None = ...,
        projection: Mapping[str, Any] | None = ...,
        skip: int = ...,
        limit: int = ...,
        no_cursor_timeout: bool = ...,
        cursor_type: CursorType = ...,
        sort: Sequence[tuple[str, int | Mapping[str, str]]] = ...,
        allow_partial_results: bool = ...,
        oplog_replay: bool = ...,
        modifiers: Mapping[str, Any] = ...,
        batch_size: int = ...,
        manipulate: bool = ...,
        collation: Collation | None = ...,
        hint: Mapping[str, int] | None = ...,
        max_scan: int | None = ...,
        max_time_ms: int | None = ...,
        max: Sequence[tuple[str, int]] | None = ...,
        min: Sequence[tuple[str, int]] | None = ...,
        return_key: bool = ...,
        show_record_id: bool = ...,
        snapshot: bool = ...,
        comment: str | None = ...,
    ) -> RawBatchCursor: ...
    def find_one(
        self,
        filter: Mapping[str, Any] | None,
        projection: Mapping[str, Any] | None = ...,
        skip: int = ...,
        limit: int = ...,
        no_cursor_timeout: bool = ...,
        cursor_type: CursorType = ...,
        sort: Sequence[tuple[str, int | Mapping[str, str]]] = ...,
        allow_partial_results: bool = ...,
        oplog_replay: bool = ...,
        modifiers: Mapping[str, Any] = ...,
        batch_size: int = ...,
        manipulate: bool = ...,
        collation: Collation | None = ...,
        hint: Mapping[str, int] | None = ...,
        max_scan: int | None = ...,
        max_time_ms: int | None = ...,
        max: Sequence[tuple[str, int]] | None = ...,
        min: Sequence[tuple[str, int]] | None = ...,
        return_key: bool = ...,
        show_record_id: bool = ...,
        snapshot: bool = ...,
        comment: str | None = ...,
        session: ClientSession | None = ...,
    ) -> dict[str, Any] | None: ...
    def find_one_and_delete(
        self,
        filter: Mapping[str, Any] | None,
        replacement: Mapping[str, Any],
        projection: Mapping[str, Any] | None = ...,
        sort: Sequence[tuple[str, int | Mapping[str, str]]] = ...,
        hint: Mapping[str, int] | None = ...,
        session: ClientSession | None = ...,
    ) -> dict[str, Any] | None: ...
    def find_one_and_replace(
        self,
        filter: Mapping[str, Any] | None,
        projection: Mapping[str, Any] | None = ...,
        sort: Sequence[tuple[str, int | Mapping[str, str]]] = ...,
        return_document: ReturnDocument = ...,
        hint: Mapping[str, int] | None = ...,
        session: ClientSession | None = ...,
    ) -> dict[str, Any] | None: ...
    def find_one_and_update(
        self,
        filter: Mapping[str, Any] | None,
        update: Mapping[str, Any],
        projection: Mapping[str, Any] | None = ...,
        sort: Sequence[tuple[str, int | Mapping[str, str]]] = ...,
        return_document: ReturnDocument = ...,
        array_filters: Sequence[Mapping[str, Any]] | None = ...,
        hint: Mapping[str, int] | None = ...,
        session: ClientSession | None = ...,
    ) -> dict[str, Any] | None: ...
    def count_documents(
        self,
        filter: Mapping[str, Any],
        session: ClientSession | None = ...,
        skip: int = ...,
        limit: int = ...,
        collation: Collation = ...,
        hint: str | Sequence[tuple[str, int]] = ...,
    ) -> int: ...
    def estimated_document_count(
        self,
        maxTimeMS: int = ...,
    ) -> int: ...
    def distinct(
        self,
        key: str,
        filter: Mapping[str, Any] | None = ...,
        session: ClientSession | None = ...,
        maxTimeMS: int = ...,
        collation: Collation = ...,
    ) -> list[Any]: ...
    def create_index(
        self,
        keys: str | Sequence[tuple[str, int]],
        name: str | None = ...,
        unique: bool = ...,
        background: bool = ...,
        sparse: bool = ...,
        bucketSize: int = ...,
        min: int = ...,
        max: int = ...,
        expireAfterSeconds: int = ...,
        partialFilterExpression: Mapping[str, Any] = ...,
        collation: Collation = ...,
        wildcardProjection: Mapping[str, Any] = ...,
        hidden: bool = ...,
    ) -> list[str]: ...
    def create_indexes(
        self,
        indexes: Sequence[IndexModel],
        session: ClientSession | None = ...,
    ) -> list[str]: ...
    def drop_index(
        self,
        index_or_name: str | Sequence[str],
        session: ClientSession | None = ...,
    ) -> None: ...
    def drop_indexes(
        self,
        session: ClientSession | None = ...,
    ) -> None: ...
    def reindex(
        self,
        session: ClientSession | None = ...,
    ) -> None: ...
    def list_indexes(
        self,
        session: ClientSession | None = ...,
    ) -> CommandCursor: ...
    def index_information(
        self,
        session: ClientSession | None = ...,
    ) -> Mapping[str, Any]: ...
    def drop(
        self,
        session: ClientSession | None = ...,
    ) -> None: ...
    def rename(
        self,
        new_name: str,
        session: ClientSession | None = ...,
        dropTarget: bool = ...,
    ) -> Any: ...
    def options(
        self,
        session: ClientSession | None = ...,
    ) -> Mapping[str, Any]: ...
    def map_reduce(
        self,
        map: str,
        reduce: str,
        out: str | Mapping[str, Any],
        full_response: bool = ...,
        session: ClientSession | None = ...,
        limit: int = ...,
    ) -> dict[str, Any]: ...
    def inline_map_reduce(
        self,
        map: str,
        reduce: str,
        full_response: bool = ...,
        session: ClientSession | None = ...,
        limit: int = ...,
    ) -> dict[str, Any]: ...
    def parallel_scan(
        self, num_cursors: int, session: ClientSession | None = ...
    ) -> list[CommandCursor]: ...
    def iniitalize_unordered_bulk_op(
        self, bypass_document_validation: bool = ...
    ) -> BulkOperationBuilder: ...
    def iniitalize_ordered_bulk_op(
        self, bypass_document_validation: bool = ...
    ) -> BulkOperationBuilder: ...
    def group(
        self,
        key: int,
        condition: Any,
        initial: Any,
        reduce: Any,
        finialize: Any | None = ...,
    ) -> Any: ...
    def count(
        self,
        filter: Mapping[str, Any],
        session: ClientSession | None = ...,
        skip: int = ...,
        limit: int = ...,
        maxTimeMS: int = ...,
        collation: Collation = ...,
        hint: str | Sequence[tuple[str, int]] = ...,
    ) -> int: ...
    def insert(
        self,
        doc_or_docs: Any,
        manipulate: bool = ...,
        check_keys: bool = ...,
        continue_on_error: bool = ...,
    ) -> Any: ...
    def save(
        self, to_save: Any, manipulate: bool = ..., check_keys: bool = ...
    ) -> Any: ...
    def update(
        self,
        spec: Any,
        document: Any,
        upsert: bool = ...,
        manipulate: bool = ...,
        multi: bool = ...,
        check_keys: bool = ...,
    ) -> Any: ...
    def remove(self, spec_or_id: Any | None = ..., multi: bool = ...) -> Any: ...
    def find_and_modify(
        self, spec_or_id: Any | None = ..., multi: bool = ..., w: int = ...
    ) -> Any: ...
    def ensure_index(
        self, key_or_list: str | Sequence[str], cache_for: int = ...
    ) -> str | None: ...
