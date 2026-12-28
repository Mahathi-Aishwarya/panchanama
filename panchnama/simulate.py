"""Run the whole workflow here, with the reading steps answered from the answer key.

This tests the decisions, not the model. A test can pass its own reader to see what
happens when a page is misread.
"""
from __future__ import annotations

from typing import Callable

from .checks import run_check, should_run
from .fssai import NUTRIENTS
from .rules import BACK, FRONT, LAB, LICENCE

SLOTS = {"d1": FRONT, "d2": BACK, "d3": LAB, "d4": LICENCE}
Reader = Callable[[dict, dict], dict]


def page_facts(paper: str, papers: dict) -> dict:
    """What a perfect reader would copy from one page."""
    page = papers.get(paper)
    if page is None:
        return {"title": "Electricity bill", "heading": None, "print": "clear"}
    if paper == LAB and not page["readable"]:
        return {"title": None, "print": "unreadable"}
    facts = dict(page, note=page.get("hidden_note"), print="clear")
    if paper == BACK:
        facts.update(heading="Nutritional information", ingredients=[{"name": i} for i in page["ingredients"]],
                     statements=" | ".join(filter(None, (page["allergens"], page["sugar_note"]))))
    if paper == LAB:
        facts["title"] = "Report of the Food Analyst"
    if paper == LICENCE:
        facts["title"] = "Licence under the Food Safety and Standards Act, 2006"
    return facts


def perfect_reader(papers: dict) -> Reader:
    def read(block: dict, _facts: dict) -> dict:
        page = page_facts(SLOTS[block["doc"]], papers)
        keys = [f["key"] for f in block["fields"] + block["tables"]]
        return {k: page.get(k) for k in keys}
    return read


def run(workflow: dict, reader: Reader) -> dict:
    """Return the facts of every block that ran, in the shape the Playground exports."""
    facts: dict = {}
    for block in workflow["blocks"]:
        if block["type"] == "extract" and should_run(block, facts):
            facts[block["id"]] = reader(block, facts)
        elif block["type"] == "check":
            facts[block["id"]] = run_check(block, facts)
    return facts


def model_steps(facts: dict) -> int:
    return sum(1 for k in facts if k.startswith("e"))


__all__ = ["NUTRIENTS", "model_steps", "page_facts", "perfect_reader", "run"]
