# ---------------------------------------------------------------------
# Time Patterns DSL compiler
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re

RC = re.compile
# Day of weeks declarations
DoW = ["mon", "tue", "wen", "thu", "fri", "sat", "sun"]

DoWRE = f"({'|'.join(DoW)})"
# Day part patterns
DAY_PATTERNS = [
    (RC(r"^(\d{2})$"), lambda day: f"(T.day == {int(day)})"),
    (
        RC(r"^(\d{2})-(\d{2})$"),
        lambda from_day, to_day: f"({int(from_day)} <= T.day <= {int(to_day)})",
    ),
    (
        RC(r"^(\d{2})\.(\d{2})$"),
        lambda day, month: f"(T.day == {int(day)} and T.month == {int(month)})",
    ),
    (
        RC(r"^(\d{2})\.(\d{2})-(\d{2})\.(\d{2})$"),
        lambda from_day, from_month, to_day, to_month: (
            f"('{from_month}{from_day}' <= ('%02d%02d' % (T.month, T.day)) <= '{to_month}{to_day}')"
        ),
    ),
    (
        RC(r"^(\d{2})\.(\d{2})\.(\d{4})$"),
        lambda day, month, year: (
            f"(T.day == {int(day)} and T.month == {int(month)} and T.year == {int(year)})"
        ),
    ),
    (
        RC(r"^(\d{2})\.(\d{2})\.(\d{4})-(\d{2})\.(\d{2})\.(\d{4})$"),
        lambda from_day, from_month, from_year, to_day, to_month, to_year: (
            f"('{from_year}{from_month}{from_day}' <= ('%04d%02d%02d' % (T.year, T.month, T.day)) <= '{to_year}{to_month}{to_day}')"
        ),
    ),
    (
        RC(rf"^{DoWRE}$", re.IGNORECASE),
        lambda dow: f"(T.weekday() == {int(DoW.index(dow.lower()))})",
    ),
    (
        RC(rf"^{DoWRE}-{DoWRE}$", re.IGNORECASE),
        lambda from_dow, to_dow: (
            f"({int(DoW.index(from_dow.lower()))} <= T.weekday() <= {int(DoW.index(to_dow))})"
        ),
    ),
]

# Time part patterns
TIME_PATTERNS = [
    (
        RC(r"^(\d{2}):(\d{2})$"),
        lambda hour, minute: f"(T.hour == {int(hour)} and T.minute == {int(minute)})",
    ),
    (
        RC(r"^(\d{2}):(\d{2})-(\d{2}):(\d{2})$"),
        lambda from_hour, from_minute, to_hour, to_minute: (
            f"({int(from_hour) * 60 + int(from_minute)} <= (T.hour * 60 + T.minute) "
            f"<= {int(to_hour) * 60 + int(to_minute)})"
        ),
    ),
]


class TimePattern:
    """Time pattern matching against a datetime object.

    A pattern is one of the following formats, or a range of two values
    in the same format separated by ``-``:

    - Day of month: ``"13"``
    - Day.month: ``"13.03"``
    - Day.month.year: ``"13.03.2005"``
    - Day of week (English short name): ``"fri"``
    - Time: ``"13:00"``, time range: ``"13:00-14:00"``

    A ``None`` pattern matches any datetime. An unknown expression
    raises ``SyntaxError``.

    Examples (for ``datetime(2005, 3, 13)``):
        TimePattern("13").match(...) -> True
        TimePattern("01-15").match(...) -> True
        TimePattern("01.03").match(...) -> False
        TimePattern("13.03.2005").match(...) -> True
        TimePattern("01.03.2005-15.03.2005").match(...) -> True
        TimePattern("sun").match(...) -> True
        TimePattern("fri-sun").match(...) -> True
        TimePattern(None).match(...) -> True
        TimePattern("zho") -> SyntaxError: Invalid expression 'zho'
    """

    def __init__(self, pattern: str | list | tuple | None) -> None:
        self.pattern = pattern
        self.code = compile(self.compile_to_python(pattern), "<string>", "eval")

    def match(self, d):
        """
        Check datetime object matches time pattern
        Returns:
            Boolean result
        """
        return eval(self.code, {"T": d})

    @classmethod
    def compile_to_python(cls, tp):
        """
        Convert a string of a list of time pattern declarations
        to the python expression
        Returns:
            Result of convert a string of a list of time pattern declarations.
        """

        def compile_pattern(P, p):
            for l, r in P:
                match = l.match(p)
                if match:
                    return r(*match.groups())
            msg = f"Invalid expression '{p}'"
            raise SyntaxError(msg)

        if tp is None:
            return "True"
        if isinstance(tp, (list, tuple)):
            if not tp:
                return "True"
            return f"({' or '.join(cls.compile_to_python(p) for p in tp)})"
        tp = tp.strip()
        if "|" in tp:
            day_pattern, time_pattern = tp.split("|")
        else:
            day_pattern = tp
            time_pattern = ""
        dpl = " or ".join(
            compile_pattern(DAY_PATTERNS, x.strip()) for x in day_pattern.split(",") if x
        )
        tpl = " or ".join(
            compile_pattern(TIME_PATTERNS, x.strip()) for x in time_pattern.split(",") if x
        )
        x = " and ".join(f"({x})" for x in [dpl, tpl] if x)
        if not x:
            return "True"
        return x


class TimePatternList:
    """
    Enclosure for a list of time patterns
    """

    def __init__(self, patterns) -> None:
        self.patterns = patterns

    def match(self, d):
        return all(tp.match(d) for tp in self.patterns)
