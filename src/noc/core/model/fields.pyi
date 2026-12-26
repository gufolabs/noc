# ----------------------------------------------------------------------
# Type stubs for noc.core.model.fields
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from typing import Any, Generic, Literal, Self, TypeVar, overload

# Third-party modules
from bson import ObjectId
from django.contrib.postgres.fields import ArrayField
from django.db import models
from django.db.models import CharField
from django.db.models.fields import Field
from django.db.models.fields.json import JSONField
from django.db.models.fields.related import ForeignKey
from django.db.models.fields.related_descriptors import ForwardManyToOneDescriptor
from pydantic import RootModel

_FieldST_contra = TypeVar("_FieldST_contra", contravariant=True, default=Any)
_FieldGT_co = TypeVar("_FieldGT_co", covariant=True, default=Any)
_DocT = TypeVar("_DocT")
_ModelT = TypeVar("_ModelT", bound=models.Model)
_ValT = TypeVar("_ValT")

#
# Scalar/array fields (CIDR, INET, MAC, CharField24, InetArray, Tags,
# ObjectIDArray, Binary, Pickled, AutoCompleteTags) keep the read (get)
# type non-nullable even when null=True: the null=True overload accepts
# `| None` on write but omits it on read. This intentionally deviates
# from django-stubs (`X | None` on read) to avoid exposing `None` at
# every use site; aligning the read type is a follow-up. The reference
# fields below (DocumentReferenceField, CachedForeignKey, PydanticField)
# are null-aware on both positions.
#

class CIDRField(Field[_FieldST_contra, _FieldGT_co]):
    @overload
    def __init__(
        self: CIDRField[str, str], *, null: Literal[False] = False, **kwargs: Any
    ) -> None: ...
    @overload
    def __init__(
        self: CIDRField[str | None, str], *, null: Literal[True], **kwargs: Any
    ) -> None: ...
    def __init__(self, *args: Any, **kwargs: Any) -> None: ...
    def db_type(self, connection: Any) -> str: ...
    def to_python(self, value: Any) -> str: ...
    def get_db_prep_value(self, value: Any, connection: Any, prepared: bool = False) -> Any: ...

class INETField(Field[_FieldST_contra, _FieldGT_co]):
    @overload
    def __init__(
        self: INETField[str, str], *, null: Literal[False] = False, **kwargs: Any
    ) -> None: ...
    @overload
    def __init__(
        self: INETField[str | None, str], *, null: Literal[True], **kwargs: Any
    ) -> None: ...
    def __init__(self, *args: Any, **kwargs: Any) -> None: ...
    def db_type(self, connection: Any) -> str: ...
    def get_db_prep_value(self, value: Any, connection: Any, prepared: bool = False) -> Any: ...

class MACField(Field[_FieldST_contra, _FieldGT_co]):
    @overload
    def __init__(
        self: MACField[str, str], *, null: Literal[False] = False, **kwargs: Any
    ) -> None: ...
    @overload
    def __init__(
        self: MACField[str | None, str], *, null: Literal[True], **kwargs: Any
    ) -> None: ...
    def __init__(self, *args: Any, **kwargs: Any) -> None: ...
    def db_type(self, connection: Any) -> str: ...
    def from_db_value(self, value: Any, expression: Any, connection: Any) -> Any: ...
    def get_db_prep_value(self, value: Any, connection: Any, prepared: bool = False) -> Any: ...

class BinaryField(Field[_FieldST_contra, _FieldGT_co]):
    @overload
    def __init__(
        self: BinaryField[Any, Any], *, null: Literal[False] = False, **kwargs: Any
    ) -> None: ...
    @overload
    def __init__(self: BinaryField[Any, Any], *, null: Literal[True], **kwargs: Any) -> None: ...
    def __init__(self, *args: Any, **kwargs: Any) -> None: ...
    def db_type(self, connection: Any) -> str: ...

class InetArrayField(Field[_FieldST_contra, _FieldGT_co]):
    @overload
    def __init__(
        self: InetArrayField[list[str], list[str]], *, null: Literal[False] = False, **kwargs: Any
    ) -> None: ...
    @overload
    def __init__(
        self: InetArrayField[list[str] | None, list[str]], *, null: Literal[True], **kwargs: Any
    ) -> None: ...
    def __init__(self, *args: Any, **kwargs: Any) -> None: ...
    def db_type(self, connection: Any) -> str: ...
    def from_db_value(self, value: Any, expression: Any, connection: Any) -> Any: ...
    def get_db_prep_value(self, value: Any, connection: Any, prepared: bool = False) -> Any: ...

class PickledField(Field[_FieldST_contra, _FieldGT_co]):
    @overload
    def __init__(
        self: PickledField[Any, Any], *, null: Literal[False] = False, **kwargs: Any
    ) -> None: ...
    @overload
    def __init__(self: PickledField[Any, Any], *, null: Literal[True], **kwargs: Any) -> None: ...
    def __init__(self, *args: Any, **kwargs: Any) -> None: ...
    def db_type(self, connection: Any) -> str: ...
    def from_db_value(self, value: Any, expression: Any, connection: Any) -> Any: ...
    def get_db_prep_value(self, value: Any, connection: Any, prepared: bool = False) -> Any: ...

class AutoCompleteTagsField(Field[_FieldST_contra, _FieldGT_co]):
    @overload
    def __init__(
        self: AutoCompleteTagsField[Any, Any], *, null: Literal[False] = False, **kwargs: Any
    ) -> None: ...
    @overload
    def __init__(
        self: AutoCompleteTagsField[Any, Any], *, null: Literal[True], **kwargs: Any
    ) -> None: ...
    def __init__(self, *args: Any, **kwargs: Any) -> None: ...
    def db_type(self, connection: Any) -> str: ...

class TagsField(Field[_FieldST_contra, _FieldGT_co]):
    @overload
    def __init__(
        self: TagsField[list[str], list[str]], *, null: Literal[False] = False, **kwargs: Any
    ) -> None: ...
    @overload
    def __init__(
        self: TagsField[list[str] | None, list[str]], *, null: Literal[True], **kwargs: Any
    ) -> None: ...
    def __init__(self, *args: Any, **kwargs: Any) -> None: ...
    def db_type(self, connection: Any) -> str: ...
    def from_db_value(self, value: Any, expression: Any, connection: Any) -> Any: ...
    def get_db_prep_value(self, value: Any, connection: Any, prepared: bool = False) -> Any: ...

class TagsContainsLookup(models.Lookup): ...

class DocumentReferenceDescriptor[DocT]:
    field: Any
    document: type[DocT] | str
    cache_name: str
    name: str
    dereference: Any
    def __init__(self, field: Any) -> None: ...
    def dereference_cached(self, value: Any) -> DocT: ...
    def dereference_uncached(self, value: Any) -> DocT: ...
    def set_dereference(self) -> None: ...
    def is_cached(self, instance: Any) -> bool: ...
    @overload
    def __get__(self, instance: None, instance_type: Any = None) -> Self: ...
    @overload
    def __get__(self, instance: Any, instance_type: Any = None) -> DocT: ...
    def __set__(self, instance: Any, value: DocT | ObjectId | str | None) -> None: ...
    def _reset_cache(self, instance: Any) -> None: ...

class DocumentReferenceField(Field[Any, _FieldGT_co], Generic[_FieldGT_co]):
    document: type[Any] | str
    @overload
    def __init__(
        self: DocumentReferenceField[_DocT],
        document: type[_DocT] | str,
        *args: Any,
        null: Literal[False] = False,
        **kwargs: Any,
    ) -> None: ...
    @overload
    def __init__(
        self: DocumentReferenceField[_DocT | None],
        document: type[_DocT] | str,
        *args: Any,
        null: Literal[True],
        **kwargs: Any,
    ) -> None: ...
    def __init__(self, document: type[Any] | str, *args: Any, **kwargs: Any) -> None: ...
    def contribute_to_class(self, cls: Any, name: str, *args: Any, **kwargs: Any) -> None: ...
    def db_type(self, connection: Any) -> str: ...
    def get_prep_value(self, value: Any) -> Any: ...
    def get_cache_name(self) -> str: ...

class CachedForeignKeyDescriptor(ForwardManyToOneDescriptor[Any]):
    def get_object(self, instance: Any) -> Any: ...

class CachedForeignKey(ForeignKey[Any, _FieldGT_co], Generic[_FieldGT_co]):
    @overload
    def __init__(
        self: CachedForeignKey[_ModelT],
        to: type[_ModelT],
        on_delete: Any,
        *,
        null: Literal[False] = False,
        **kwargs: Any,
    ) -> None: ...
    @overload
    def __init__(
        self: CachedForeignKey[_ModelT | None],
        to: type[_ModelT],
        on_delete: Any,
        *,
        null: Literal[True],
        **kwargs: Any,
    ) -> None: ...
    def __init__(
        self,
        to: type[models.Model] | str,
        on_delete: Any,
        *args: Any,
        **kwargs: Any,
    ) -> None: ...

class CharField24(CharField[_FieldST_contra, _FieldGT_co]):
    @overload
    def __init__(
        self: CharField24[str, str], *, null: Literal[False] = False, **kwargs: Any
    ) -> None: ...
    @overload
    def __init__(
        self: CharField24[str | None, str], *, null: Literal[True], **kwargs: Any
    ) -> None: ...
    def __init__(self, *args: Any, **kwargs: Any) -> None: ...
    def db_type(self, connection: Any) -> str: ...

class ObjectIDArrayField(ArrayField[_FieldST_contra, _FieldGT_co]):
    @overload
    def __init__(
        self: ObjectIDArrayField[list[str], list[str]],
        size: int | None = None,
        *,
        null: Literal[False] = False,
        **kwargs: Any,
    ) -> None: ...
    @overload
    def __init__(
        self: ObjectIDArrayField[list[str] | None, list[str]],
        size: int | None = None,
        *,
        null: Literal[True],
        **kwargs: Any,
    ) -> None: ...
    def __init__(self, size: int | None = None, **kwargs: Any) -> None: ...
    def db_type(self, connection: Any) -> str: ...
    def get_db_prep_value(self, value: Any, connection: Any, prepared: bool = False) -> Any: ...
    def validate(self, value: Any, model_instance: Any) -> None: ...

class PydanticField(JSONField[Any, _FieldGT_co], Generic[_FieldGT_co]):
    schema: type[RootModel[_FieldGT_co]] | None
    @overload
    def __init__(
        self: PydanticField[_ValT],
        verbose_name: Any = None,
        name: str | None = None,
        encoder: Any = None,
        decoder: Any = None,
        schema: type[RootModel[_ValT]] | None = None,
        *,
        null: Literal[False] = False,
        **kwargs: Any,
    ) -> None: ...
    @overload
    def __init__(
        self: PydanticField[_ValT | None],
        verbose_name: Any = None,
        name: str | None = None,
        encoder: Any = None,
        decoder: Any = None,
        schema: type[RootModel[_ValT]] | None = None,
        *,
        null: Literal[True],
        **kwargs: Any,
    ) -> None: ...
    def __init__(
        self,
        verbose_name: Any = None,
        name: str | None = None,
        encoder: Any = None,
        decoder: Any = None,
        schema: Any = None,
        **kwargs: Any,
    ) -> None: ...
    def get_db_prep_value(self, value: Any, connection: Any, prepared: bool = False) -> Any: ...
    def validate(self, value: Any, model_instance: Any) -> None: ...
