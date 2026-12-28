"""Draw every test file and write the answer key.

    python make_cases.py            all files into cases/
    python make_cases.py F03 C01    only these
"""
import csv
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from pathlib import Path

from panchnama.cases import CASES
from panchnama.render import save_case

ROOT = Path(__file__).resolve().parent / "cases"


def write_key() -> None:
    ROOT.mkdir(exist_ok=True)
    with open(ROOT / "expected.csv", "w", newline="", encoding="utf-8") as out:
        table = csv.writer(out, lineterminator="\n")
        table.writerow(["file", "what is in it", "expected answer", "expected points"])
        for case in CASES:
            table.writerow([case.id, case.title, case.outcome, " ".join(case.codes)])
    truth = {case.id: case.papers for case in CASES}
    (ROOT / "truth.json").write_text(json.dumps(truth, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


def main() -> None:
    wanted = set(sys.argv[1:])
    chosen = [c for c in CASES if not wanted or c.id in wanted]
    with ProcessPoolExecutor(4) as pool:
        list(pool.map(partial(save_case, root=ROOT), chosen))
    write_key()
    print(f"wrote {len(chosen)} files to {ROOT.name}/")


if __name__ == "__main__":
    main()
