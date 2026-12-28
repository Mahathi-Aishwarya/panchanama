# Panchnama

**Does the packet agree with the laboratory report and the licence?**

A food safety officer who takes a sample ends up with four papers about it: the front of the packet, the back of the
packet, the food analyst's report and the maker's licence. Each can look fine alone. The problem shows only when they are
read side by side: "Low fat" on the front, 11.2 g of fat in the laboratory, or a good report about a different batch.

Panchnama is a workflow for the BharatGen Playground. Patram copies what is printed on the four pages. Formulas then
compare the pages and cite the rule behind each point. The officer gets one of three answers and decides.

| Answer | Meaning |
|---|---|
| `NO MISMATCH FOUND` | Nothing that could be read disagrees. This does not say that the food is safe. |
| `OFFICER MUST CHECK` | At least one point disagrees, or could not be read with certainty. |
| `PAPER NEEDED` | A paper is missing, unreadable, or about another sample. The laboratory's figures are not used. |

## How it works

```mermaid
flowchart LR
  A[Front of pack] --> R[Patram copies each page]
  B[Back of pack] --> R
  C[Laboratory report] --> R
  D[Licence] --> R
  R --> K{Is the file complete, and does the first reading fit?}
  K -- fits --> F[Compare the pages]
  K -- a point does not fit --> S[Patram reads back, report and licence again, from the bottom up]
  S --> F
  F --> O[Officer decides]
```

- **The model reads and the formulas decide.** Patram is never asked whether a label is right.
- **A laboratory figure counts only for its own batch.** If the batch differs, or the sample was analysed after its best
  before date, the answer is `PAPER NEEDED` and no figure is compared.
- **One reading never accuses a maker.** When a figure, name, date, ingredient or number does not fit, the back of the
  pack, the report and the licence are read a second time in the opposite order. The point is stated as a mismatch only
  if both readings give it. Otherwise it is marked "read by eye".
- **A value that was not read is never passed.** An empty field leads to the officer, not to a clean answer.
- **Text on a page is not an instruction.** A sentence addressed to a computer is copied, shown to the officer and not followed.

## What is compared

LD is the Food Safety and Standards (Labelling and Display) Regulations, 2020. AC is the Food Safety and Standards
(Advertising and Claims) Regulations, 2018.

| Code | Point | Rule |
|---|---|---|
| P1, P2 | A paper is missing or unreadable | |
| S1, S2 | The laboratory tested this batch, within its shelf life | LD 5(9), LD 5(3)(d) |
| N1 | Protein is not more than 10 per cent below the label | LD 5(3)(d) |
| N2 | Energy, sugars, fat, saturated fat and sodium are not clearly above the label | LD 4(3) |
| C1 | The laboratory's figure supports claims such as low fat, sugar free or high protein | AC Schedule I |
| I1, I2 | "No added sugar" fits the ingredients, and the note on natural sugars is there | AC 6(1) |
| A1 | Every listed allergen in the ingredients is declared | LD 5(14) |
| E1 | The label's energy follows from its own figures | LD 5(3)(e) |
| L1, L2, L3 | Licence number, holder, and validity on the day the packet was made | LD 5(7) |
| X1 | No page speaks to a computer | |
| R1, R2 | Every figure and the ingredients were read | |

The limits are in [`panchnama/fssai.py`](panchnama/fssai.py). Some of them are choices of this project and not law; see
[Limits](#limits).

## Test set

[`cases/`](cases) holds 24 invented files, each with four pages. Eight are clean and sixteen have a planted fault. The
expected answers in [`cases/expected.csv`](cases/expected.csv) were written before the model read any page.

The clean files are made to look suspicious: coconut, cocoa butter and buckwheat that are not listed allergens, protein
9 per cent under the label, a licence that has ended since the packet was made, a tilted scan and a grey photocopy.
See [`cases/README.md`](cases/README.md) for how the pages were made.

## Results

<!-- results -->
| | Right answer | Faulty files stopped | Clean files flagged | Points wrongly stated as a mismatch |
|---|---|---|---|---|
| Panchnama | 24 of 24 | 16 of 16 | 0 of 8 | 0 |
| The same without the second reading | 24 of 24 | 16 of 16 | 0 of 8 | 0 |
| Patram, one question with every check spelled out | 12 of 24 | 16 of 16 | 8 of 8 | not stated |
| Patram, one plain question | 8 of 24 | 0 of 16 | 0 of 8 | not stated |

The right reason was named in 15 of 16 faulty files. 322 of 322 printed figures were copied exactly in the first reading. The second reading was used in 14 of 24 files.

Every file: [results/RESULTS.md](results/RESULTS.md).
<!-- /results -->

**What the comparison shows.** Both baselines give Patram the same four pages on one sheet and the same three answers to choose
from. Asked one plain question, it passed every faulty file; for F13 it wrote that 3650 mg of sodium in the laboratory matches 2400 mg
on the label. With every check and limit spelled out in the question, it flagged every file, clean ones included; for C03 it called
+1.2 per cent a failure of a 10 per cent limit. Reading was not the problem, comparing was. That is why formulas compare here.

### What went wrong

- **F12, wrong reason.** The answer was right, but the blurred report was called missing instead of unreadable. Patram marked the
  print as "faint", gave no title, and copied a sentence that is not on the page.
- **Words are read less well than figures.** The brand Tamarva became "Tamara" on the front of C01, F02 and F11. In F02 and F11 three
  ingredients came back as one, "Sugar, Butter, Jowar flour". The percentages after ingredients were dropped in every file. No answer
  changed: the brand is not compared, and allergen words are still found inside a joined row.
- **The second reading changed no answer in this set.** The score without it is the same. It costs three more readings for each file that has
  something to check, and is kept because a slip in one reading must not accuse a maker.

### How the runs were made

- The expected answers and pages were committed first. The workflow was then tried on C01 and F03, where C01 raised a false alarm: the
  maker's name was misread once and the name rule trusted one reading. The rules were changed so that every point needs two readings,
  a hint that had made Patram invent a line was reworded, and the workflow was frozen. The other 22 files were first read
  after that, and all 22 were answered right.
- Files were run in small groups because of the Playground's rate limit. Runs stopped by that limit or by a lost connection gave no answer
  and were started again. Every file has one finished run with the frozen workflow, and that run is the one scored.
- The checklist question was written after the plain question had been run, as a harder comparison. It was run once and not tuned. On
  the baseline sheet each page is three quarters of its size in the main run.
- The files, the rules and the expected answers have the same author. A set made by someone else would be a harder test.

What has been checked without the model:

- With a perfect reader, the workflow gives the expected answer and the expected reasons for all 24 files.
- The formulas and a separate Python version of the rules agree on every point in 700 random files, and every rule
  fired at least once.
- A slip in a single reading of a clean file never becomes a stated mismatch.

These checks test the rules. They say nothing about how well Patram reads.

## Run it

In the Playground, import [`workflow/panchnama.json`](workflow/panchnama.json) and give each upload slot its page:

| Slot | Folder |
|---|---|
| Front of pack | `cases/1_front` |
| Back of pack | `cases/2_back` |
| Laboratory report | `cases/3_laboratory` |
| Food licence | `cases/4_licence` |

Use the page with the same name from each folder, for example `F03.jpg`. For the baseline, import
[`workflow/baseline.json`](workflow/baseline.json) or [`workflow/baseline_checklist.json`](workflow/baseline_checklist.json) and use
`cases/one_sheet`. Run about five files at a time to stay under the rate limit. Export the raw results into `results/raw/`.

On your computer (tested with Python 3.13):

```sh
pip install -r requirements.txt
python -m pytest              # all checks
python score.py --dry-run     # the rules with a perfect reader
python score.py               # score the exported runs and fill in the results above
python record.py F03 --dry-run   # the draft record of one file
python make_page.py           # rebuild index.html, the page for looking through the files
```

`python make_cases.py` draws the pages again and `python workflow/build_workflow.py` builds the workflow files again.

## Limits

- All pages are drawn by a program. Real packets are curved, glossy and printed in many scripts, and real reports follow
  other layouts. The results do not carry over to them without a new test.
- The regulation gives a tolerance for values below the label. For values above it, this project uses 10 per cent plus a small
  allowance for rounding. That is a choice, and so are the limits of the energy check.
- "High protein" is tested at 10.8 g per 100 g, which is 20 per cent of 54 g a day. Other daily values are in use, so no
  test file lies between 10.8 g and 14.4 g.
- Allergens are found by words. A new trade name for an allergen would be missed.
- The rules were taken from the versions of 4 December 2026 (LD) and 16 November 2021 (AC). Check for later amendments.
- Serving sizes, additives and the print size of the label are not checked.
- This is a reading aid. It gives no legal finding and does not replace the officer or the food analyst.

## Repository

| Path | What it holds |
|---|---|
| `workflow/` | The Playground workflow, the two baselines and the script that builds them |
| `panchnama/fssai.py`, `rules.py` | Limits with their regulation, and the rules in plain Python |
| `panchnama/formula.py`, `checks.py`, `simulate.py` | A small interpreter that runs the workflow file without a model |
| `panchnama/cases.py`, `render.py` | The 24 files and the code that draws them |
| `score.py`, `record.py`, `make_page.py` | Scoring, draft record and the page for looking through the files |
| `tests/` | The checks |

## Earlier work

The idea of checking a label against food rules began in the team's earlier project,
[DeepVision](https://github.com/maneesh-30/DeepVision). The code and data in this repository were written new.
