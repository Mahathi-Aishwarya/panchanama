Round 2 as the Playground gave it, one record for each file. `python score_lottery.py 2` reads these files.

| File | Workflow |
|---|---|
| `panchnama.json` | `workflow/panchnama_v1.json`, the version that was frozen before round 2 |
| `checklist.json` | `workflow/baseline_checklist.json` |

Each record keeps the file name, how the run ended and every value the workflow read or worked out. The timing and the repeated prompts of the
export are left out. Files H06 to H10 were stopped once by the rate limit and H21 to H25 once by a request that hung. Neither run gave an answer, and
those files were run again.
