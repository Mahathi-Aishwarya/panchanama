"""A local interpreter for the formulas used in BharatGen Playground Check blocks.

The Playground evaluates formulas such as

    if(count(fe.items[*].batch) > 0, "ok", "missing")

inside its Check blocks. Running them here makes it possible to test every rule of
the workflow without a model call. A path that passes through ``[*]`` or
``[name=value]`` gives a list, and operators work on lists item by item.
"""
from __future__ import annotations

import datetime as dt
import math
import re
from typing import Any

TOKEN = re.compile(
    r"""\s*(?:
      (?P<num>\d+(?:\.\d+)?)
    | (?P<str>"[^"]*")
    | (?P<op>&&|\|\||==|!=|>=|<=|[-+*/<>(),])
    | (?P<path>@?[A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z_][A-Za-z0-9_]*|\[[^\]]*\])*)
    )""",
    re.X,
)
DATE = re.compile(r"^\s*(\d{1,2})[-/. ](\d{1,2}|[A-Za-z]{3,9})[-/. ](\d{4})\s*$")
ISO_DATE = re.compile(r"^\s*(\d{4})-(\d{1,2})-(\d{1,2})\s*$")
MONTHS = {m: i + 1 for i, m in enumerate(
    "jan feb mar apr may jun jul aug sep oct nov dec".split())}


class FormulaError(ValueError):
    """The formula cannot be parsed or uses something unknown."""


def to_date(value: Any) -> dt.date | None:
    """Read 14-03-2026, 14/03/2026, 14 Mar 2026 or 2026-03-14."""
    if not isinstance(value, str):
        return None
    try:
        iso = ISO_DATE.match(value)
        if iso:
            return dt.date(*map(int, iso.groups()))
        match = DATE.match(value)
        if not match:
            return None
        day, month, year = match.groups()
        number = int(month) if month.isdigit() else MONTHS.get(month[:3].lower(), 0)
        return dt.date(int(year), number, int(day))
    except ValueError:
        return None


def to_number(value: Any) -> float | None:
    if isinstance(value, bool):
        return float(value)
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        try:
            return float(value.replace(",", "").strip())
        except ValueError:
            return None
    return None


def flat(values: Any) -> list:
    if isinstance(values, list):
        return [x for v in values for x in flat(v)]
    return [values]


def known(values: Any) -> list:
    return [v for v in flat(values) if v is not None and v != ""]


def lift(func, *args):
    """Apply func to single values, or item by item when an argument is a list."""
    args = tuple(a[0] if isinstance(a, list) and len(a) == 1 else a for a in args)
    lengths = {len(a) for a in args if isinstance(a, list)}
    if not lengths:
        return func(*args)
    if len(lengths) > 1:
        raise FormulaError(f"lists of different lengths: {sorted(lengths)}")
    size = lengths.pop()
    return [lift(func, *(a[i] if isinstance(a, list) else a for a in args))
            for i in range(size)]


def compare(op: str, a: Any, b: Any) -> bool:
    """Compare two values. A missing value never satisfies a comparison, not even !=."""
    if a is None or b is None:
        return False
    if op == "==":
        x, y = to_number(a), to_number(b)
        if x is not None and y is not None:
            return x == y
        return str(a).strip().lower() == str(b).strip().lower()
    if op == "!=":
        return not compare("==", a, b)
    x: Any = to_date(a)
    y: Any = to_date(b)
    if x is None or y is None:
        x, y = to_number(a), to_number(b)
    if x is None or y is None:
        return False
    return {">": x > y, "<": x < y, ">=": x >= y, "<=": x <= y}[op]


def arithmetic(op: str, a: Any, b: Any) -> float | None:
    x, y = to_number(a), to_number(b)
    if x is None or y is None or (op == "/" and y == 0):
        return None
    return {"+": x + y, "-": x - y, "*": x * y, "/": x / y if y else None}[op]


def _has(text: Any, *needles: Any) -> bool:
    if text is None:
        return False
    low = str(text).lower()
    return any(str(n).lower() in low for n in known(list(needles)))


def _days(start: Any, end: Any) -> int | None:
    a, b = to_date(start), to_date(end)
    return (b - a).days if a and b else None


def _digits(value: Any) -> float | None:
    found = re.sub(r"\D", "", "" if value is None else str(value))
    return float(found) if found else None


def _lastword(value: Any) -> str | None:
    words = str(value or "").split()
    return words[-1] if words else None


def _first(*args: Any) -> Any:
    found = known(list(args))
    return found[0] if found else None


def _number(func):
    def inner(value: Any) -> float | None:
        x = to_number(value)
        return None if x is None else func(x)
    return inner


FUNCTIONS = {
    "count": lambda *a: len(known(list(a))),
    "howmany": lambda *a: sum(1 for v in flat(list(a)) if v is True),
    "sum": lambda *a: sum(x for x in map(to_number, known(list(a))) if x is not None),
    "max": lambda *a: max((x for x in map(to_number, known(list(a))) if x is not None), default=None),
    "min": lambda *a: min((x for x in map(to_number, known(list(a))) if x is not None), default=None),
    "first": _first,
    "has": lambda text, *n: lift(lambda t: _has(t, *n), text),
    "not": lambda v: lift(lambda x: not x, v),
    "abs": lambda v: lift(_number(abs), v),
    "floor": lambda v: lift(_number(math.floor), v),
    "days": lambda a, b: lift(_days, a, b),
    "digits": lambda v: lift(_digits, v),
    "lastword": lambda v: lift(_lastword, v),
}


class Formula:
    """A parsed formula. Call it with the facts collected so far."""

    LEVELS = (("||",), ("&&",), ("==", "!=", ">=", "<=", ">", "<"), ("+", "-"), ("*", "/"))

    def __init__(self, text: str):
        self.text = text
        self.tokens: list[tuple[str, str]] = []
        position = 0
        while position < len(text.rstrip()):
            match = TOKEN.match(text, position)
            if not match:
                raise FormulaError(f"cannot read {text[position:position + 20]!r}")
            self.tokens.append((match.lastgroup or "", match.group(match.lastgroup)))
            position = match.end()
        self.at = 0
        self.tree = self._binary(0)
        if self.at != len(self.tokens):
            raise FormulaError(f"unexpected {self.tokens[self.at][1]!r} in {text!r}")

    def _peek(self) -> str | None:
        return self.tokens[self.at][1] if self.at < len(self.tokens) else None

    def _take(self, expected: str | None = None) -> tuple[str, str]:
        if self.at >= len(self.tokens):
            raise FormulaError(f"formula ends too early: {self.text!r}")
        token = self.tokens[self.at]
        if expected and token[1] != expected:
            raise FormulaError(f"expected {expected!r}, found {token[1]!r} in {self.text!r}")
        self.at += 1
        return token

    def _binary(self, level: int):
        if level == len(self.LEVELS):
            return self._atom()
        left = self._binary(level + 1)
        while self.at < len(self.tokens) and self.tokens[self.at][0] == "op" \
                and self._peek() in self.LEVELS[level]:
            operator = self._take()[1]
            left = ("binary", operator, left, self._binary(level + 1))
        return left

    def _atom(self):
        kind, value = self._take()
        if value == "(":
            inner = self._binary(0)
            self._take(")")
            return inner
        if value == "-":
            return ("binary", "-", ("value", 0.0), self._atom())
        if kind == "num":
            return ("value", float(value))
        if kind == "str":
            return ("value", value[1:-1])
        if kind != "path":
            raise FormulaError(f"unexpected {value!r} in {self.text!r}")
        if value in ("true", "false"):
            return ("value", value == "true")
        if self._peek() != "(":
            return ("path", value)
        if value != "if" and value not in FUNCTIONS:
            raise FormulaError(f"unknown function {value!r}")
        self._take("(")
        args = []
        while self._peek() != ")":
            args.append(self._binary(0))
            if self._peek() == ",":
                self._take()
        self._take(")")
        return ("call", value, args)

    def __call__(self, facts: dict) -> Any:
        return self._run(self.tree, facts)

    def _run(self, node, facts: dict) -> Any:
        kind = node[0]
        if kind == "value":
            return node[1]
        if kind == "path":
            return look_up(node[1], facts)
        if kind == "call":
            if node[1] == "if":
                test, yes, no = node[2]
                return self._if(self._run(test, facts), yes, no, facts)
            return FUNCTIONS[node[1]](*(self._run(a, facts) for a in node[2]))
        _, operator, left, right = node
        a, b = self._run(left, facts), self._run(right, facts)
        if operator == "&&":
            return lift(lambda x, y: bool(x) and bool(y), a, b)
        if operator == "||":
            return lift(lambda x, y: bool(x) or bool(y), a, b)
        if operator in "+-*/":
            return lift(lambda x, y: arithmetic(operator, x, y), a, b)
        return lift(lambda x, y: compare(operator, x, y), a, b)

    def _if(self, test, yes, no, facts):
        if isinstance(test, list):
            return lift(lambda t, y, n: y if t else n, test, self._run(yes, facts), self._run(no, facts))
        return self._run(yes if test else no, facts)


def look_up(path: str, facts: dict) -> Any:
    """Follow a path such as fe.items[type=lab report].batch through the facts."""
    current: Any = facts
    is_list = False
    for part in re.findall(r"@?[A-Za-z_][A-Za-z0-9_]*|\[[^\]]*\]", path):
        if part.startswith("["):
            rows = flat(current) if isinstance(current, list) else ([] if current is None else [current])
            test = part[1:-1]
            if test != "*":
                name, _, wanted = test.partition("=")
                rows = [r for r in rows if isinstance(r, dict) and str(r.get(name)) == wanted]
            current, is_list = rows, True
        elif is_list:
            current = [r.get(part) if isinstance(r, dict) else None for r in current]
        else:
            current = current.get(part) if isinstance(current, dict) else None
    return current


def evaluate(text: str, facts: dict) -> Any:
    return Formula(text)(facts)
