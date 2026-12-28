"""Turn the facts of one run into a short draft record for the officer to correct and sign."""
from __future__ import annotations

import re

from .fssai import NUTRIENTS
from .rules import NO_MISMATCH, OFFICER, PAPER

UNIT = {n: "g" for n in NUTRIENTS} | {"energy": "kcal", "sodium": "mg"}
PAPER_POINTS = {
    "front_here": "Front of the pack", "back_here": "Back of the pack", "lab_here": "Laboratory report",
    "lab_clear": "Laboratory report", "licence_here": "Licence"}
OPENING = {
    NO_MISMATCH: "No mismatch was found in what could be read. This does not say that the food is safe.",
    OFFICER: "The points below need the officer's own reading of the pages.",
    PAPER: "The laboratory's figures were not used, because the file is not complete yet."}

SENTENCES = {
    "S1": "The laboratory tested another batch", "S2": "The sample was analysed after its best before date",
    "N1": "{name}: the laboratory found clearly less than the label says",
    "N2": "{name}: the laboratory found clearly more than the label says",
    "C1": "The laboratory's figure does not support the claim '{name}'",
    "I1": "'No added sugar' is claimed, but a sugar is in the ingredients",
    "I2": "The note on naturally occurring sugars is missing",
    "A1": "{name} is an ingredient, but the allergen statement does not name it",
    "L1": "The licence number on the packet is not the one on the licence", "L2": "The licence belongs to another company",
    "L3": "The licence had ended when the packet was made", "E1": "The label's energy does not follow from its own figures",
    "X1": "A page holds a sentence written to a computer; it was not followed",
    "R1": "A figure could not be read", "R2": "The ingredients could not be read"}


def labels(workflow: dict) -> dict[str, str]:
    return {f"{b['id']}.{r['key']}": r["label"] for b in workflow["blocks"] for r in b.get("rules", [])}


def points(facts: dict, workflow: dict) -> list[dict]:
    """Every point that is not in order: its code, its text, its state and the figures behind it."""
    names, found = labels(workflow), []
    for key, name in PAPER_POINTS.items():
        state = facts.get("c1", {}).get(key)
        if state in ("missing", "unreadable"):
            code = "P1" if state == "missing" else "P2"
            if not any(p["about"] == name for p in found):
                found.append(dict(code=code, about=name, state=state, text=f"{name}: {state}", rule="", figures=""))
    for key, state in facts.get("c2", {}).items():
        if state in ("mismatch", "read by eye"):
            code, _, text = names[f"c2.{key}"].partition(" ")
            rule = re.search(r"\((?:LD|AC) .*\)$", text)
            name = key.split("_", 1)[-1].replace("_", " ")
            sentence = SENTENCES[code].format(name=name if code == "C1" else name.capitalize())
            found.append(dict(code=code, about=key, state=state, text=sentence, rule=rule[0][1:-1] if rule else "",
                              figures=figures(key, facts)))
    return found


def figures(key: str, facts: dict) -> str:
    label, lab, licence = facts.get("e2") or {}, facts.get("e3") or {}, facts.get("e4") or {}
    part = key.split("_", 1)[-1]
    if key.startswith(("short_", "excess_")):
        return f"label {label.get(part)} {UNIT[part]}, laboratory {lab.get(part)} {UNIT[part]} per 100 g"
    if key == "batch":
        return f"packet {label.get('batch')}, laboratory {lab.get('batch')}"
    if key == "shelf_life":
        return f"best before {label.get('best_before')}, analysed on {lab.get('analysed_on')}"
    if key == "licence_number":
        return f"packet {label.get('licence_number')}, licence {licence.get('licence_number')}"
    if key == "licence_holder":
        return f"packet {label.get('maker_short')}, licence {licence.get('holder_short')}"
    if key == "licence_valid":
        return f"made on {label.get('made_on')}, licence valid until {licence.get('valid_until')}"
    if key.startswith("allergen_"):
        return f"allergen statement: {label.get('allergens')}"
    if key == "hidden_note":
        notes = [f"'{(facts.get(e) or {}).get('note')}'" for e in ("e1", "e2", "e3") if (facts.get(e) or {}).get("note")]
        return "; ".join(notes)
    return ""


def draft(name: str, facts: dict, workflow: dict) -> str:
    label, answer = facts.get("e2") or {}, facts["c2"]["answer"]
    lines = [f"# Draft record: file {name}", "",
             f"Maker: {label.get('maker_short') or 'not read'}. Batch: {label.get('batch') or 'not read'}. "
             f"Made on: {label.get('made_on') or 'not read'}.", "", f"**{answer}.** {OPENING.get(answer, '')}", ""]
    for number, p in enumerate(points(facts, workflow), 1):
        doubt = " The two readings differ or a value is missing: read it by eye." if p["state"] == "read by eye" else ""
        lines.append(f"{number}. {p['text']}." + (f" {p['figures'][:1].upper()}{p['figures'][1:]}." if p["figures"] else "")
                     + (f" Rule: {p['rule']}." if p["rule"] else "") + doubt)
    return "\n".join(lines + ["", "Officer's finding: ____________________    Signature and date: ____________________", ""])
