# ---------------------------------------------------------------------
# fm.classificationrule application
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re

# Third-party modules
import orjson
from django.http import HttpRequest
from django.template import Context, Template

# NOC modules
from noc.core.clickhouse.connect import connection
from noc.core.fm.event import Event, EventSource
from noc.core.i18n import t
from noc.core.validators import is_objectid
from noc.models.eventclass import EventClass
from noc.models.eventclassificationrule import EventClassificationRule
from noc.models.mib import MIB
from noc.services.web.apps.fm.eventrecord import EventRecord
from noc.services.web.base.extdocapplication import CategoryTreeMixin, ExtDocApplication, api


def get_event(event_id: str) -> EventRecord | None:
    """
    Fetch an event from ClickHouse by event_id
    """
    sql = f"""select
        e.event_id, e.ts,
        e.event_class as event_class_bi_id,
        e.managed_object as managed_object_bi_id,
        e.start_ts, e.source, e.raw_vars, e.resolved_vars, e.vars
        from events e
        where e.event_id = '{event_id}'
        limit 1
        format JSONEachRow
    """
    res = connection().execute(sql, return_raw=True).decode()
    if res:
        return EventRecord.create_from_dict(orjson.loads(res))
    return None


class EventClassificationRuleApplication(CategoryTreeMixin, ExtDocApplication):
    """
    EventClassificationRule application
    """

    title = t("app-title-classificationrule")
    menu = [t("app-group-setup"), t("nav-classificationrule")]
    model = EventClassificationRule
    query_condition = "icontains"

    @api.post("^test/$", access="test")
    def api_test(self, request: HttpRequest):
        q = self.deserialize(request.body)
        errors = []
        patterns = []
        result = False
        # Get data
        data = {}
        vars = {}
        required_vars = set()
        r_patterns = []
        event_class = None
        subject = None
        body = None
        if "data" in q:
            if is_objectid(q["data"]):
                event = get_event(q["data"])
                if event:
                    data = event.raw_vars.copy()
                    mo = event.managed_object
                    data["profile"] = mo.profile.name if mo else ""
                    data["source"] = event.source
                else:
                    errors.append(f"Event not found: {q['data']}")
            else:
                # Decode json
                try:
                    e = self.deserialize(q["data"])
                except Exception:
                    errors.append("Cannot decode JSON")
                    e = None
                if isinstance(e, list):
                    e = e[0]
                if not isinstance(e, dict) or "raw_vars" not in e:
                    errors.append("Invalid JSON data")
                else:
                    data = e["raw_vars"]
                    if "profile" in e:
                        data["profile"] = e["profile"]
                    if "source" in e:
                        data["source"] = e["source"]
            if data.get("source") == "SNMP Trap":
                # Resolve MIBs
                data.update(MIB.resolve_vars(data))
        # Check event class
        if "event_class" in q:
            event_class = self.get_object_or_404(EventClass, id=q["event_class"])
            for v in event_class.vars:
                if v.required:
                    required_vars.add(v.name)
                    vars[v.name] = "MISSED!"
        # Check patterns
        if "patterns" in q:
            for p in q["patterns"]:
                if "key_re" in p and "value_re" in p:
                    k = None
                    v = None
                    try:
                        k = re.compile(p["key_re"])
                    except re.error as why:
                        errors.append(f"Invalid key regular expression <<<{p['key_re']}>>>: {why}")
                    try:
                        v = re.compile(p["value_re"])
                    except re.error as why:
                        errors.append(
                            f"Invalid value regular expression <<<{p['value_re']}>>>: {why}"
                        )
                    if k and v:
                        patterns.append((k, v))
        # Try to match rule
        if patterns and not errors:
            s_patterns = []
            i_patterns = []
            for pkey, pvalue in patterns:
                matched = False
                for k in data:
                    k_match = pkey.search(k)
                    if k_match:
                        v_match = pvalue.search(data[k])
                        if v_match:
                            # Line match
                            # Update vars
                            v = {}
                            v.update(k_match.groupdict())
                            v.update(v_match.groupdict())
                            vars.update(v)
                            # Save patterns
                            s_patterns.append(
                                {
                                    "status": True,
                                    "key": k,
                                    "value": data[k],
                                    "key_re": pkey.pattern,
                                    "value_re": pvalue.pattern,
                                    "vars": [{"key": k, "value": v[k]} for k in v],
                                }
                            )
                        else:
                            i_patterns.append(
                                {
                                    "status": False,
                                    "key": k,
                                    "value": data[k],
                                    "key_re": pkey.pattern,
                                    "value_re": pvalue.pattern,
                                    "vars": {},
                                }
                            )
                        matched = True
                        break
                if not matched:
                    i_patterns.append(
                        {
                            "status": False,
                            "key": None,
                            "value": None,
                            "key_re": pkey.pattern,
                            "value_re": pvalue.pattern,
                            "vars": {},
                        }
                    )
            if s_patterns and not i_patterns:
                result = True
            r_patterns = s_patterns + i_patterns
        # Calculate rule variables
        if q.get("vars"):
            for v in q["vars"]:
                if v["value"].startswith("="):
                    # Evaluate
                    try:
                        vars[v["name"]] = eval(v["value"][1:], {}, vars)
                    except Exception as why:
                        errors.append(f"Error when evaluating '{v['name']}': {why}")
                else:
                    vars[v["name"]] = v["value"]
        # Check required variables
        errors.extend(
            f"Missed required variable: {rvars}" for rvars in required_vars if rvars not in vars
        )
        # Fill event class template
        if event_class:
            # lang = "en"
            ctx = Context(vars)
            subject = Template(event_class.subject_template).render(ctx)
            body = Template(event_class.body_template).render(ctx)
        # Check expression
        r = {"result": result}
        if errors:
            r["errors"] = errors
        if vars:
            r["vars"] = [{"key": k, "value": vars[k]} for k in vars]
        if r_patterns:
            r["patterns"] = r_patterns
        if subject:
            r["subject"] = subject
        if body:
            r["body"] = body
        return r

    IGNORED_OIDS = {"RFC1213-MIB::sysUpTime.0", "SNMPv2-MIB::sysUpTime.0"}

    @api.post("^from_event/(?P<event_id>[0-9a-f]{24})/$", access="create")
    def api_from_event(self, request: HttpRequest, event_id):
        """
        Create classification rule from event
        """
        q = self.parse_request_query(request)
        source = EventSource(q["source"])
        return Event.get_rule(
            source,
            message=q.get("message"),
            labels=q.get("labels"),
            data=q.get("data"),
            snmp_trap_oid=q.get("snmp_trap_oid"),
        )
