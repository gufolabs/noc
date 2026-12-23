# ----------------------------------------------------------------------
# Test ResourceMixin contract
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from typing import cast

# NOC modules
from noc.core.model.mixins.resource import ResourceMixin
from noc.models import RESOURCE_MODELS, get_model, iter_model_id


def test_resource_mixin_contract() -> None:
    """
    Every registry model with a resource_prefix is a ResourceMixin
    member; the derived prefix map matches RESOURCE_MODELS.
    """
    prefixes: dict[str, str] = {}
    for model_id in iter_model_id():
        model = get_model(model_id)
        prefix = getattr(model, "resource_prefix", None)
        if prefix is None:
            continue
        assert issubclass(model, ResourceMixin), f"{model_id}: not a ResourceMixin member"
        assert prefix not in prefixes, f"resource prefix {prefix!r} is not unique"
        prefixes[prefix] = model_id
    assert prefixes, "no resource models found in the registry"
    assert prefixes == RESOURCE_MODELS, (
        f"RESOURCE_MODELS drift: derived={prefixes} declared={RESOURCE_MODELS}"
    )


def test_resource_as_resource_inheritance() -> None:
    """Object/Interface use the inherited method; SubInterface overrides it."""
    assert (
        cast("type[ResourceMixin]", get_model("inv.Object")).as_resource
        is ResourceMixin.as_resource
    )
    assert (
        cast("type[ResourceMixin]", get_model("inv.Interface")).as_resource
        is ResourceMixin.as_resource
    )
    assert (
        cast("type[ResourceMixin]", get_model("inv.SubInterface")).as_resource
        is not ResourceMixin.as_resource
    )


def test_resource_as_reference() -> None:
    """The inherited as_resource() builds the documented reference."""
    # Third-party modules
    from bson.objectid import ObjectId

    oid = ObjectId()
    for prefix, model_id in RESOURCE_MODELS.items():
        model = cast("type[ResourceMixin]", get_model(model_id))
        instance = model()
        instance.id = oid
        assert instance.as_resource() == f"{prefix}:{oid}"
        if model_id == "inv.SubInterface":
            # The override ignores the subcomponent path
            assert instance.as_resource("eth1") == f"{prefix}:{oid}"
        else:
            assert instance.as_resource("eth1") == f"{prefix}:{oid}:eth1"
