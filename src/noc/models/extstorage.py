# ----------------------------------------------------------------------
# ExtStorage model
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Future imports
from __future__ import annotations

# Python modules
from pathlib import Path

# Third-party modules
from gufo.blob.sync import BlobBase, BlobError, open_blob
from mongoengine.document import Document
from mongoengine.fields import StringField

# NOC modules
from noc.core.model.decorator import on_delete_check
from noc.core.model.mixins.by_id.document import DocumentByIdMixin
from noc.core.model.mixins.by_name.document import DocumentByNameMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin


@on_delete_check(
    check=[
        ("sa.ManagedObjectProfile", "config_mirror_storage"),
        ("sa.ManagedObjectProfile", "beef_storage"),
        ("sa.ManagedObjectProfile", "config_download_storage"),
    ]
)
class ExtStorage(ModelIdMixin, DocumentByNameMixin, DocumentByIdMixin, Document):
    meta = {"collection": "extstorages", "strict": False, "auto_create_index": False}
    _model_id = "main.ExtStorage"

    name = StringField(unique=True, required=True)
    url = StringField()
    description = StringField()
    type = StringField(
        choices=[  # ty: ignore[invalid-argument-type]
            ("config_mirror", "Config Mirror"),
            ("config_upload", "Config Upload"),
            ("beef", "Beef"),
            ("beef_test", "Beef Test"),
            ("beef_test_config", "Beef Test Config"),
        ]
    )

    StorageErrors = (BlobError, KeyError)

    def __str__(self) -> str:
        return self.name

    @classmethod
    def from_url(cls, url: str) -> BlobBase:
        """
        Open blob from url.

        Args:
            url: Blob URL

        Returns:
            Blob object

        Raises:
            StorageErrors: on any error
        """
        return open_blob(url)

    def get_storage(self) -> BlobBase:
        """
        Get Blob object.

        To be used in context managers like:

        ```python
        with my_storage.storage as blob:
            ...
        ```

        Returns:
            BlobBase subclass instance
        """
        return open_blob(self.url)

    def read_bytes(self, path: str) -> bytes:
        """
        Read bytes from path.

        Args:
            path: File path.

        Returns:
            Received bytes.

        Raises:
            StorageErrors: on error.
        """
        with self.get_storage() as blob:
            return blob[path]

    def write_bytes(self, path: str | Path, data: bytes) -> None:
        """
        Write data to storage.

        Args:
            path: File path.
            data: data to store.

        Raises:
            StorageErorrs on any error.
        """
        with self.get_storage() as blob:
            blob[str(path)] = data

    @classmethod
    def read_bytes_from_ref(cls, ref: str) -> bytes:
        """
        Read bytes from reference.

        Reference has a form of `<name>:<path>`. Where:

        - `name` - ExtStorage name.
        - `path` - Resource path inside the storage.

        Args:
            ref: Reference.

        Returns:
            Received bytes.

        Raises:
            StorageErorrs: On any error.
        """
        if ":" not in ref:
            msg = f"Invalid ref format: {ref}"
            raise BlobError(msg)
        storage_name, path = ref.split(":", 1)
        storage = cls.get_by_name(storage_name)
        if not storage:
            msg = f"Invalid storage: {storage_name}"
            raise BlobError(msg)
        return storage.read_bytes(path)

    @property
    def is_config_mirror(self) -> bool:
        return self.type == "config_mirror"

    @property
    def is_beef(self) -> bool:
        return self.type == "beef"

    @property
    def is_beef_test(self) -> bool:
        return self.type == "beef_test"

    @property
    def is_beef_test_config(self) -> bool:
        return self.type == "beef_test_config"
