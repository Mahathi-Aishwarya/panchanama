# Panchnama

**Does the packet agree with the laboratory report and the licence?**

[Look through the 24 plain files](https://mahathi-aishwarya.github.io/panchanama/) · [Video, 2:32](https://youtu.be/uhN0Uq9d_pE) · [Workflow file](workflow/panchnama.json)

A food safety officer who takes a sample ends up with four papers about it: the front of the packet, the back of the
packet, the food analyst's report and the maker's licence. Each can look fine alone. The problem shows only when they are
read side by side: "Low fat" on the front, 11.2 g of fat in the laboratory, or a good report about a different batch.

Panchnama is a workflow for the BharatGen Playground. Patram copies what is printed on the four pages. Formulas then
compare the pages and cite the rule behind each point. The officer gets one of three answers and decides.

**Tested on 96 files in three rounds, with the expected answers committed first.** All 60 faulty files were stopped. The answer was right for
24 of 24 plain files, 27 of 36 harder ones, and 33 of 36 new ones after the rule that failed was corrected. One question to Patram with every
check spelled out stopped the faulty files too, but flagged all 36 clean files as well; Panchnama flagged 7.

![Six of the test pages: a front, a photocopied back, a phone photo, a photocopy of a laboratory report, a bilingual report and a licence](docs/pages.jpg)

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
  if both readings give it. Otherwise it is marked "read by eye". This helped less than hoped; see
  [what went wrong](#what-went-wrong-besides).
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

96 invented files with four pages each, in three rounds. For every round, the pages and the expected answers were committed before the
frozen workflow read them.

| Round | Files | Clean, faulty | What is new in it | Workflow |
|---|---|---|---|---|
| [1](cases) | 24 | 8, 16 | One layout for each paper. Clean files made to look suspicious: coconut, cocoa butter, protein 9 per cent short, a licence that ended after the packet was made. | first version |
| [2](cases_round2) | 36 | 14, 22 | Drawn by lot from a seed. Three new layouts for each paper, Hindi with English, amounts per serving before amounts per 100 g. Fax, fold, glare, stain, low resolution, phone photo. | first version, unchanged |
| [3](cases_round3) | 36 | 14, 22 | A new draw. One more layout for each paper: nutrition as running text, a report that prints declared next to found, a licence as a letter. Photocopies of photocopies and small tilted phone photos. | corrected after round 2, then frozen |

## Results

<!-- rounds -->
| Round | What answered | Right answer | 95% range | Faulty files stopped | Clean files flagged |
|---|---|---|---|---|---|
| 1 | **Panchnama, first version** | 24 of 24 | 86 to 100% | 16 of 16 | 0 of 8 |
| 1 | Patram, one question with every check | 12 of 24 | 31 to 69% | 16 of 16 | 8 of 8 |
| 1 | Patram, one plain question | 8 of 24 | 18 to 53% | 0 of 16 | 0 of 8 |
| 2 | **Panchnama, first version** | 27 of 36 | 59 to 86% | 22 of 22 | 4 of 14 |
| 2 | Patram, one question with every check | 19 of 36 | 37 to 68% | 22 of 22 | 14 of 14 |
| 3 | **Panchnama, corrected version** | 33 of 36 | 78 to 97% | 22 of 22 | 3 of 14 |
| 3 | Patram, one question with every check | 17 of 36 | 32 to 63% | 22 of 22 | 14 of 14 |
<!-- /rounds -->

The range is the 95 per cent Wilson interval: how far the true share could plausibly be from the one measured. Every file, with what was
expected and what came back: [round 1](results/RESULTS.md), [round 2](results/ROUND2.md), [round 3](results/ROUND3.md).

### Round 1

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

Both comparisons give Patram the same four pages on one sheet and the same three answers to choose from. Asked one plain question,
it passed every faulty file; for F13 it wrote that 3650 mg of sodium in the laboratory matches 2400 mg on the label. With every check and
limit spelled out in the question, it flagged every file in all three rounds, clean ones included; for C03 it called +1.2 per cent a failure of a 10 per cent limit.
Reading was not the problem, comparing was. That is why formulas compare here.

### Round 2: the workflow failed, and why

The first version got 27 of 36 right. Patram had read 496 of 497 figures exactly, through faxes, folds and phone photos. All nine
errors came from one rule of ours: it knew a laboratory report by the words "analyst", "analysis" or "laboratory" in its title. Pages titled
"TEST REPORT" were read perfectly and then called missing. Four clean files were flagged for that reason, and five faulty files were sent back for a
paper that was there.

The rule now looks at what is on the page: a date of analysis and most of the figures make it a laboratory report under any title. Nothing
else was changed. The nine files are now [tests](tests/test_lottery.py) that replay what Patram read.

### Round 3: the corrected version on new files

33 of 36 right, on files drawn and committed before the corrected version read any of them. All 22 faulty files were stopped and 21 for the right reason.
Every report was recognised, under any title. Patram read 776 of 783 figures, numbers and dates exactly.

Three clean files were flagged, and each time one character had been misread on a damaged page:

| File | Page | Printed | Read, both times | Effect |
|---|---|---|---|---|
| J07 | licence with a stain | 19917025396276 | 19917025396270 | licence number stated as different |
| J09 | back, photocopy of a photocopy | 19920024589171 | 19920024588171 | licence number stated as different |
| J22 | report, photocopy of a photocopy | 1.9 g | 19 g | saturated fat stated as far above the label |

The same slip hit J18, a faulty file: 4.4 g of sugars became 44 g and added two mismatches that are not there. The draft shows the officer
both values, but it states these points as mismatches, which is too firm. The workflow was not changed after this round, so the file in this
repository is the one that was tested.

### What went wrong besides

- **F12, wrong reason.** The answer was right, but the blurred report was called missing instead of unreadable. Patram marked the
  print as "faint" and copied a sentence that is not on the page. The corrected version calls such a page unreadable.
- **Words are read less well than figures.** In round 1 the brand Tamarva became "Tamara" on three fronts, and in F02 and F11 three
  ingredients came back as one, "Sugar, Butter, Jowar flour". The percentages after ingredients were often dropped. No answer changed: the brand
  is not compared, and allergen words are still found inside a joined row.
- **The second reading did not earn its place.** Over all 96 files it changed no answer. It removed one of six false mismatches (J13, a digit lost
  from a licence number), turned two true ones into "read by eye", and added 20 such points that the pages do not have. When a mark is damaged, Patram misreads
  it the same way again. Reading a sharper picture of only the disputed line is the next thing to try, not a third reading of the same page.

### How the runs were made

- Round 1 was tried on C01 and F03 first, where C01 raised a false alarm: the maker's name was misread once and the name rule trusted one
  reading. The rules were changed so that every point needs two readings, a hint that had made Patram invent a line was
  reworded, and the workflow was frozen. The other 22 files were first read after that. Rounds 2 and 3 had no trial.
- The new layouts of round 3 were drawn before the corrected version was run, by the same author who wrote the correction.
- Files were run in small groups because of the Playground's rate limit. Runs stopped by that limit, by a lost connection or by a request that hung
  gave no answer and were started again. Every file has one finished run, and that run is the one scored.
- In round 3 the checklist question was first shown the licence alone for J01 to J06, by a mistake in the upload. Those six answers were thrown away
  and the question was asked again with the right sheets.
- The checklist question was written after the plain question had been run, as a harder comparison, and was not tuned. The plain question was
  asked in round 1 only. On the comparison sheet each page is three quarters of its size in the main run.
- The files, the rules and the expected answers have the same author. A set made by someone else would be a harder test.

What has been checked without the model:

- With a perfect reader, the workflow gives the expected answer for all 96 files.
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
`cases/one_sheet`. The folders of rounds 2 and 3 are built the same way. Run about five files at a time to stay under the rate limit. Export the
raw results into `results/raw/`, `results/round2/` or `results/round3/`.

On your computer (tested with Python 3.13):

```sh
pip install -r requirements.txt
python -m pytest              # all checks
python score.py --dry-run     # the rules with a perfect reader
python score.py               # score the runs of round 1 and fill in its table above
python score_lottery.py 3     # score round 3 (or 2) and write results/ROUND3.md
python score_lottery.py all   # fill in the overview of all rounds above
python record.py F03 --dry-run   # the draft record of one file
python make_page.py           # rebuild index.html, the page for looking through the files
```

`python make_cases.py` draws the pages of round 1 again and `python workflow/build_workflow.py` builds the workflow files again.
`python make_lottery.py 3` draws round 3 again; this needs `pip install playwright` and Microsoft Edge.

## Limits

- All pages are drawn by a program. Real packets are curved, glossy and printed in many scripts, and real reports follow
  other layouts, as round 2 showed. The results do not carry over to them without a new test.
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
| `workflow/panchnama_v1.json` | The first version, which made the runs of rounds 1 and 2 |
| `panchnama/cases.py`, `render.py` | The 24 files of round 1 and the code that draws them |
| `panchnama/lottery.py`, `lottery_pages.py` | The draw of rounds 2 and 3, their layouts and their damage |
| `score.py`, `score_lottery.py` | Scoring |
| `record.py`, `make_page.py` | Draft record and the page for looking through the files of round 1 |
| `results/` | Raw readings and scores of every round |
| `tests/` | The checks |

## Earlier work

The idea of checking a label against food rules began in the team's earlier project,
[DeepVision](https://github.com/maneesh-30/DeepVision). The code and data in this repository were written new.
