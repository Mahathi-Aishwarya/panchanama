# The 24 files

Every brand, company, laboratory, person and number on these pages is invented. Every page is marked SPECIMEN. Licence
numbers start with 199 so that they cannot be mistaken for real ones. No emblem or logo of any authority is used.

- `1_front`, `2_back`, `3_laboratory`, `4_licence`: one page for each file, with the same name in every folder.
- `one_sheet`: the same four pages on one sheet, for the baseline.
- `expected.csv`: the answer each file should get, and the codes of its points. Written by hand before any live run.
- `truth.json`: everything that is printed on the pages, used to count misread figures.

`C01` to `C08` are clean. `F01` to `F16` have a planted fault. The pages are drawn by `make_cases.py` at 150 dots per inch,
with paper grain. `C05` and `F16` are tilted, `C08` is a photocopy, and the laboratory report of `F12` is blurred on purpose
until its figures cannot be read. In `F11` an electricity bill lies where the laboratory report should be.
