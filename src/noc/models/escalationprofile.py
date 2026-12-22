# ---------------------------------------------------------------------
# EscalationProfile model
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Future imports

# Python modules
import datetime as dt
from typing import Any, ClassVar

# Third-party modules
from mongoengine.document import Document
from mongoengine.fields import (
    BooleanField,
    EmbeddedDocumentListField,
    EnumField,
    IntField,
    StringField,
)

# NOC modules
from noc.core.change.decorator import change
from noc.core.fm.enum import AlarmAction, GroupType
from noc.core.fm.request import ActionConfig, ActionItem, AlarmActionRequest
from noc.core.model.decorator import on_delete_check
from noc.core.model.mixins.by_id.document import DocumentByIdMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.tt.types import TTSystemConfig
from noc.models.partials.escalationaction import EscalationAction  # noqa: F401
from noc.models.partials.escalationprofile_escalationitem import EscalationItem  # noqa: F401
from noc.models.partials.ttsystemitem import TTSystemItem  # noqa: F401
from noc.models.types.alarmwatch import Effect
from noc.models.types.escalationpolicy import EscalationPolicy

from .activealarm import ActiveAlarm
from .group import Group
from .ttsystem import TTSystem
from .user import User


@change
@on_delete_check(
    check=[
        ("fm.Escalation", "profile"),
        ("fm.AlarmRule", "escalation_profile"),
    ]
)
class EscalationProfile(ModelIdMixin, DocumentByIdMixin, Document):
    """
    Description Escalation chain
    Attributes:
        end_condition: Condition when escalation ended.
            * Delay
            * Repeat
            * Alarm close (Event Close)
            * Manual
            * Close Alarm (after end)
    """

    _model_id = "fm.EscalationProfile"

    _id_cache_maxsize: ClassVar[int] = 50
    _id_cache_ttl: ClassVar[int] = 60

    meta = {"collection": "escalationprofiles", "strict": False, "auto_create_index": False}

    name = StringField(unique=True, required=True)
    description = StringField()
    escalation_policy = EnumField(EscalationPolicy, default=EscalationPolicy.ROOT)
    #     choices=["never", "rootfirst", "root", "alwaysfirst", "always"], default="root"
    # )
    tt_system_config = EmbeddedDocumentListField(TTSystemItem)
    actions = EmbeddedDocumentListField(EscalationAction)
    maintenance_policy = StringField(choices=["w", "i", "e"], default="end")
    alarm_consequence_policy = StringField(
        required=True,
        choices=[
            ("D", "Disable"),
            ("a", "Escalate with alarm timestamp"),
            ("c", "Escalate with current timestamp"),
        ],
        default="a",
    )
    end_condition = StringField(
        required=True,
        choices=[
            ("CR", "Close Root"),
            ("CA", "Close All"),
            ("E", "End Chain"),
            ("CT", "Close TT"),  # By Adapter
            ("M", "Manual"),  # By Adapter
        ],
        default="a",
    )
    # Close alarm after End
    close_alarm = BooleanField(default=False)
    escalations = EmbeddedDocumentListField(EscalationItem)  # Chain
    repeat_escalations = StringField(
        choices=[
            ("N", "Newer"),
            ("S", "Severity Change"),
            ("D", "After delay"),
        ],
        default="N",
    )
    repeat_delay = IntField(default=60)
    # set_labels ?
    telemetry_sample = IntField(default=0)

    # Caches

    def __str__(self) -> str:
        return self.name

    def get_actions(
        self,
        user: User | None = None,
        group: Group | None = None,
    ) -> frozenset[AlarmAction]:
        """
        Getting TT System Action support

        Args:
            user:
            group:
        """
        r = []
        for a in self.actions:
            if user and user != a.user:
                # Group
                continue
            if group and group != a.group:
                continue
            if a.ack:
                r += [AlarmAction.ACK, AlarmAction.UN_ACK]
            if a.close:
                r.append(AlarmAction.CLEAR)
        return frozenset(r)

    def get_tt_system_config(self, tt_system: TTSystem) -> TTSystemConfig:
        r = tt_system.get_config()
        for item in self.tt_system_config:
            if item.tt_system.id != tt_system.id:
                continue
            if item.login:
                r.login = item.login
            if item.global_limit:
                r.global_limit = item.global_limit
            if item.max_escalation_retries:
                r.max_escalation_retries = item.max_escalation_retries
            if item.pre_reason:
                r.pre_reason = item.pre_reason
            break
        return r

    @property
    def alarm_wait_ended(self) -> bool:
        """Alarm must wait escalation ended before close"""
        return self.end_condition in ("CT", "M")

    def allowed_escalation(self, alarm: ActiveAlarm, check_active_groups: bool = False) -> bool:
        """
        Job Leader
        * Always First
        * Root
        * Root First
        """
        if self.escalation_policy == EscalationPolicy.ALWAYS:
            # Not control unique!
            return True
        if self.escalation_policy == EscalationPolicy.ROOT:
            # Not allowed Group escalation
            return not (alarm.root or alarm.group_type.value)
        if alarm.group_type != GroupType.NEVER and not self.escalation_policy.allowed_group:
            # Not allowed Group escalation
            return False
        if (
            alarm.group_type == GroupType.NEVER
            and self.escalation_policy.value in {1, 3}
            and not alarm.groups
            and check_active_groups
        ):
            # Not allowed escalation alarm without active group
            return False
        if self.escalation_policy == EscalationPolicy.ROOT_FIRST:
            return not bool(alarm.root)
        # EscalationPolicy.ALWAYS_FIRST
        return True

    def from_alarm(self, alarm: ActiveAlarm) -> AlarmActionRequest:
        """"""
        actions = []
        for e in self.escalations:
            if e.tt_system:
                cfg = self.get_tt_system_config(e.tt_system)
                actions += e.get_config(
                    tt_login=cfg.login,
                    pre_reason=cfg.pre_reason,
                    promote_item=cfg.promote_item,
                )
            else:
                actions += e.get_config()
        ma = []
        for a in self.actions:
            ma += a.get_config()
        return AlarmActionRequest(
            item=ActionItem(alarm=str(alarm.id)),
            item_policy=self.escalation_policy,
            end_condition=self.end_condition,
            start_at=alarm.timestamp,
            actions=actions,
            allowed_actions=ma,
        )

    def get_delay(self) -> int:
        return self.escalations[0].delay

    @classmethod
    def get_config(cls, profile: EscalationProfile) -> dict[str, Any]:
        """Build job config"""
        actions = []
        for e in profile.escalations:
            if e.tt_system:
                cfg = profile.get_tt_system_config(e.tt_system)
                actions += e.get_config(
                    tt_login=cfg.login,
                    pre_reason=cfg.pre_reason,
                    promote_item=cfg.promote_item,
                )
            else:
                actions += e.get_config()
        if profile.close_alarm:
            # @todo options after end sequence
            actions.append(ActionConfig(action=AlarmAction.CLEAR, delay=9999))
        ma = []
        for a in profile.actions:
            ma += a.get_config()
        r = {
            "id": str(profile.id),
            "name": profile.name,
            "actions": [a.model_dump() for a in actions],
            "allowed_actions": [aa.model_dump() for aa in ma],
        }
        if profile.repeat_escalations == "D":
            r |= {"repeat_delay": profile.repeat_delay, "max_repeats": 2}
        return r

    @classmethod
    def watch_escalation(cls, pid: str, alarm: ActiveAlarm, force: bool = False) -> None:
        """Check Alarm fow"""
        profile = EscalationProfile.get_by_id(pid)
        if not profile:
            # Unknown escalation Profile
            return
        if not profile.allowed_escalation(alarm):
            return
        # After
        delay = profile.get_delay()
        if profile.alarm_consequence_policy == "a":
            after = alarm.timestamp + dt.timedelta(seconds=delay)
        else:
            after = dt.datetime.now().replace(microsecond=0)
        # Group
        root_only = False
        if profile.escalation_policy in {EscalationPolicy.ROOT, EscalationPolicy.ROOT_FIRST}:
            root_only = True
        alarm.add_watch(
            Effect.ESCALATION,
            key=str(profile.id),
            once=False,
            after=after,
            root_only=root_only,
            keep_args=True,
        )
