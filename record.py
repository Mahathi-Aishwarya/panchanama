"""Write the draft record of one file.

    python record.py F03              from the exported run in results/raw/
    python record.py F03 --dry-run    from the answer key
"""
import sys

from panchnama.cases import CASES
from panchnama.record import draft
from panchnama.simulate import perfect_reader, run
from score import WORKFLOW, load


def main() -> None:
    names = [a for a in sys.argv[1:] if not a.startswith("-")]
    case = next((c for c in CASES if names and c.id == names[0]), None)
    if case is None:
        sys.exit(__doc__)
    facts = run(WORKFLOW, perfect_reader(case.papers)) if "--dry-run" in sys.argv else load()[0].get(case.id)
    if not facts or "c2" not in facts:
        sys.exit(f"no exported run of {case.id} in results/raw/. Try --dry-run.")
    print(draft(case.id, facts, WORKFLOW))


if __name__ == "__main__":
    main()
