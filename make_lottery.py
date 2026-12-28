"""Draw the files of a lottery round and write their answer key.

    python make_lottery.py 2          all files of round 2 into cases_round2/
    python make_lottery.py 2 H05      only these pages
"""
import csv
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from pathlib import Path

from panchnama.lottery import HARD
from panchnama.lottery_pages import draw
from panchnama.rules import PAPERS

ROOT = Path(__file__).resolve().parent


def main() -> None:
    name, wanted = sys.argv[1], set(sys.argv[2:])
    cases, root = HARD[name], ROOT / f"cases_round{name}"
    root.mkdir(exist_ok=True)
    chosen = [c for c in cases if not wanted or c.id in wanted]
    with ProcessPoolExecutor(4) as pool:
        list(pool.map(partial(draw, root=root), [chosen[i::4] for i in range(4)]))
    with open(root / "expected.csv", "w", newline="", encoding="utf-8") as out:
        table = csv.writer(out, lineterminator="\n")
        table.writerow(["file", "what is in it", "expected answer", "expected points", *(f"{p}: layout, damage" for p in PAPERS)])
        for c in cases:
            table.writerow([c.id, c.title, c.outcome, " ".join(c.codes), *(f"{c.scan[p]['layout']}, {c.scan[p]['damage']}" for p in PAPERS)])
    truth = {c.id: c.papers for c in cases}
    (root / "truth.json").write_text(json.dumps(truth, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(f"wrote {len(chosen)} files to {root.name}/")


if __name__ == "__main__":
    main()
