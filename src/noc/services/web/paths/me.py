# ----------------------------------------------------------------------
# /api/ui/me endpoint
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from typing import Annotated

# Third-party modules
from fastapi import APIRouter, Depends

# NOC modules
from noc.core.palette import get_avatar_bg_color, get_fg_color
from noc.core.service.deps.user import get_current_user
from noc.models.user import User

from ..models.me import GroupItem, MeResponse

router = APIRouter()


@router.get("/api/ui/me", response_model=MeResponse, tags=["ui"])
def get_me(user: Annotated[User, Depends(get_current_user)]) -> MeResponse:
    label_bg = get_avatar_bg_color(user.id)
    return MeResponse(
        id=str(user.id),
        username=user.username,
        first_name=user.first_name or None,
        last_name=user.last_name or None,
        email=user.email or None,
        groups=[GroupItem(id=str(g.id), name=g.name) for g in user.groups.all()],
        avatar_url=user.avatar_url,
        avatar_label=user.avatar_label,
        avatar_label_fg=get_fg_color(label_bg),
        avatar_label_bg=label_bg,
    )
