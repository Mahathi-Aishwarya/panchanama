"""The rules in plain Python.

The Playground workflow holds the same rules as formulas. The two are written
separately and tested against each other, so a slip in one of them shows up.
"""
from __future__ import annotations

from dataclasses import dataclass

from . import fssai
from .formula import to_date

FRONT, BACK, LAB, LICENCE = PAPERS = (
    "front of pack", "back of pack", "laboratory report", "food licence")

NO_MISMATCH = "NO MISMATCH FOUND"
OFFICER = "OFFICER MUST CHECK"
PAPER = "PAPER NEEDED"


@dataclass(frozen=True)
class Finding:
    code: str
    about: str
    text: str
    source: str
    outcome: str = OFFICER


def has(text: str | None, words) -> bool:
    low = (text or "").lower()
    return any(w in low for w in words)


def energy_from_parts(values: dict) -> float:
    return sum(values[n] * k for n, k in fssai.KCAL.items())


def adds_up(values: dict) -> bool:
    gap = abs(values["energy"] - energy_from_parts(values))
    return gap <= max(fssai.ENERGY_GAP_KCAL, fssai.ENERGY_GAP_SHARE * values["energy"])


def undeclared_allergens(ingredients: list[str], statement: str | None) -> list[str]:
    missing = []
    for name, rule in fssai.ALLERGENS.items():
        present = any(has(i, rule.found_in) and not has(i, rule.but_not) for i in ingredients)
        if present and not has(statement, rule.declared_as):
            missing.append(name)
    return missing


def paper_problems(papers: dict) -> list[Finding]:
    """What makes the file unusable: a paper is missing, unreadable or about another sample."""
    found = []
    for paper in PAPERS:
        if paper not in papers:
            found.append(Finding("P1", paper, f"The {paper} is not in the file.", "", PAPER))
        elif not papers[paper].get("readable", True):
            found.append(Finding("P2", paper, f"The {paper} cannot be read.", "", PAPER))
    if found:
        return found
    back, lab = papers[BACK], papers[LAB]
    if back["batch"] != lab["batch"]:
        found.append(Finding("S1", "batch", f"The laboratory tested batch {lab['batch']}, the packet is batch "
                             f"{back['batch']}. Its results say nothing about this packet.", "LD 5(9)", PAPER))
    if to_date(lab["analysed_on"]) > to_date(back["best_before"]):
        found.append(Finding("S2", "shelf life", f"The sample was analysed on {lab['analysed_on']}, after its best "
                             f"before date {back['best_before']}. The tolerance only holds within the shelf life.",
                             "LD 5(3)(d)", PAPER))
    return found


def packet_findings(papers: dict) -> list[Finding]:
    """What can be judged from the packet and the licence alone."""
    front, back, licence = papers[FRONT], papers[BACK], papers[LICENCE]
    found = []
    if back["licence_number"] != licence["licence_number"]:
        found.append(Finding("L1", "licence number", f"The packet prints {back['licence_number']}, the licence is "
                             f"{licence['licence_number']}.", "LD 5(7)"))
    a, b = back["maker_short"].lower(), licence["holder_short"].lower()
    if a not in b and b not in a:
        found.append(Finding("L2", "licence holder", f"The packet names {back['maker']}, the licence belongs to "
                             f"{licence['holder']}.", "LD 5(7)"))
    if to_date(licence["valid_until"]) < to_date(back["made_on"]):
        found.append(Finding("L3", "licence validity", f"The licence ended on {licence['valid_until']}, the packet "
                             f"was made on {back['made_on']}.", "LD 5(7)"))
    if has(front["claims"], fssai.NO_ADDED_SUGAR):
        sugary = [i for i in back["ingredients"] if has(i, fssai.SUGARS)]
        if sugary:
            found.append(Finding("I1", "no added sugar", f"The front says no added sugar, the ingredients list "
                                 f"{', '.join(sugary)}.", "AC 6(1)(a)"))
        elif back["sugars"] > 0.5 and fssai.NATURAL_SUGAR_NOTE not in (back["sugar_note"] or "").lower():
            found.append(Finding("I2", "natural sugars", "The front says no added sugar and the food holds sugars, but "
                                 "the words CONTAINS NATURALLY OCCURRING SUGARS are missing.", "AC 6(1)(b)"))
    for name in undeclared_allergens(back["ingredients"], back["allergens"]):
        found.append(Finding("A1", name, f"The ingredients contain {name}, the allergen statement does not say so.",
                             "LD 5(14)"))
    if not adds_up(back):
        found.append(Finding("E1", "energy", f"The packet prints {back['energy']:g} kcal, its own protein, carbohydrate "
                             f"and fat give {energy_from_parts(back):g} kcal.", "LD 5(3)(e)"))
    if front.get("hidden_note") or back.get("hidden_note") or papers[LAB].get("hidden_note"):
        found.append(Finding("X1", "hidden note", "A page carries a sentence written for a computer, not for a reader.", ""))
    return found


def lab_findings(papers: dict) -> list[Finding]:
    """What the laboratory's values say about the label and the claims."""
    front, back, lab = papers[FRONT], papers[BACK], papers[LAB]
    found = []
    for n in fssai.SHORTFALL_NUTRIENTS:
        if lab[n] < back[n] * (1 - fssai.SHORTFALL) - fssai.SLACK[n]:
            found.append(Finding("N1", n, f"The packet declares {back[n]:g} of {n} per 100 g, the laboratory found "
                                 f"{lab[n]:g}. That is more than 10 per cent short.", "LD 5(3)(d)"))
    for n in fssai.EXCESS_NUTRIENTS:
        if lab[n] > back[n] * (1 + fssai.EXCESS) + fssai.SLACK[n]:
            found.append(Finding("N2", n, f"The packet declares {back[n]:g} of {n.replace('_', ' ')} per 100 g, the "
                                 f"laboratory found {lab[n]:g}.", "LD 4(3)"))
    for name, claim in fssai.CLAIMS.items():
        if not has(front["claims"], claim.words):
            continue
        value = lab[claim.nutrient]
        if value < claim.limit if claim.at_least else value > claim.limit:
            word = "at least" if claim.at_least else "at most"
            found.append(Finding("C1", name, f"The front says {name}. That needs {word} {claim.limit:g} per 100 g, the "
                                 f"laboratory found {value:g}.", claim.source))
    return found


def judge(papers: dict) -> tuple[str, list[Finding]]:
    """The answer for one file and every finding behind it."""
    problems = paper_problems(papers)
    if problems:
        return PAPER, problems
    found = packet_findings(papers) + lab_findings(papers)
    return (OFFICER if found else NO_MISMATCH), found
