"""Run the Check blocks of a Playground workflow on facts that were already read."""
from __future__ import annotations

from typing import Any

from .formula import compare, evaluate, known, look_up


def single(value: Any) -> Any:
    if isinstance(value, list):
        return value[0] if len(value) == 1 else (known(value) or None)
    return value


def rule_value(rule: dict, facts: dict) -> Any:
    return single(evaluate(rule["calc"], facts) if rule.get("calc") else look_up(rule["field"], facts))


def rule_passes(rule: dict, value: Any) -> bool:
    if rule["op"] == "present":
        return value is not None and value != ""
    if rule["op"] == "equals":
        wanted = {"true": True, "false": False}.get(rule["value"], rule["value"])
        return value is wanted if isinstance(wanted, bool) else compare("==", value, wanted)
    raise ValueError(f"operator {rule['op']!r} is not used by this workflow")


def should_run(block: dict, facts: dict) -> bool:
    when = block.get("when")
    if not when:
        return True
    value = facts.get(when["block"], {}).get(when["field"])
    return rule_passes({"op": when["op"], "value": when["value"]}, value)


def run_check(block: dict, facts: dict) -> dict:
    """Evaluate one Check block. Later rules can use the keys of earlier ones."""
    result: dict = {}
    problems = 0
    for rule in block["rules"]:
        value = rule_value(rule, {**facts, block["id"]: result})
        passed = rule_passes(rule, value)
        problems += not passed
        if rule.get("key"):
            result[rule["key"]] = value
    result.update(problems=problems, passed=problems == 0)
    return result
