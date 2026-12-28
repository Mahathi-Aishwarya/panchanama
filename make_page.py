"""Write index.html, a page for looking through the 24 files, their answers and draft records.

    python make_page.py

Until runs are exported to results/raw/, the page says that no live run is shown.
"""
from __future__ import annotations

import html
import json
from pathlib import Path

from panchnama.cases import CASES
from panchnama.record import points
from panchnama.render import FOLDERS
from score import RAW, WORKFLOW, answer, load

ROOT = Path(__file__).resolve().parent


def main() -> None:
    runs, baseline, checklist, _ = load() if RAW.exists() else ({}, {}, {}, [])
    files = [dict(id=c.id, title=c.title, expected=c.outcome, got=answer(runs[c.id]) if c.id in runs else None,
                  asked=baseline.get(c.id), listed=checklist.get(c.id), points=points(runs[c.id], WORKFLOW) if c.id in runs else []) for c in CASES]
    data = json.dumps(dict(files=files, folders=[[k.capitalize(), v] for k, v in FOLDERS.items()]), ensure_ascii=False)
    page = (ROOT / "page.template.html").read_text(encoding="utf-8")
    note = f"The answers are recorded from Playground runs of {len(runs)} files." if runs else "No live run is shown yet. The expected answers were written first."
    page = page.replace("__NOTE__", html.escape(note)).replace("__DATA__", data.replace("</", "<\\/"))
    (ROOT / "index.html").write_text(page, encoding="utf-8", newline="\n")
    print("wrote index.html")


if __name__ == "__main__":
    main()
