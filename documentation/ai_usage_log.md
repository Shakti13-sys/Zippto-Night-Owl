# AI usage and validation log (M7)

The analysis, documentation and code to date were produced by an AI assistant (Claude), with decisions A1–A15 made by the project owner. No independent human code review is recorded yet.

| Phase | AI assistance | Checks applied |
|---|---|---|
| 1 | Project and data inspection, methodology, architecture | Owner reviewed and approved the three audit reports |
| 2 | Cleaning pipeline, tests, cleaning report | Build validations, independent `csv` recount, synthetic edge cases, injected faults |

## Documented mistakes

**Duplicate types were misclassified.**
- What went wrong: the first pipeline version reported 1,053 exact and 2,649 other duplicates. Blank `delivered_minutes` values did not compare as equal after typing.
- How it was identified: the split disagreed with the Phase 1 profile (1,133 / 2,569), although the 3,702 total matched.
- Correction: compare the untouched source text. A regression test and an independent recount now cover it.

**An audit check was too narrow.**
- What went wrong: Phase 1 checked discount against GMV on non-test rows only, so 171 test rows with discount above GMV were not reported.
- How it was identified: the pipeline's validation stopped the first build.
- Correction: the rule is scoped to real orders explicitly and the finding is added to the dataset audit.

## Phases 3–12

| Phase | AI assistance | Checks applied |
|---|---|---|
| 3 | Margin SQL, 12 questions | Every column recomputed in pandas; injected faults |
| 4–6 | Experiment, customers, forecast | Independent pandas/SciPy recomputation; backtests; leakage test |
| 7–8 | FastAPI, frontend integration | API reconciliation tests; browser run of every route |
| 9–12 | Memo, recommendation, documentation | Figures generated from computed results; screenshot and PDF review |

## Further mistakes

**The cross-check claimed more than it tested (Phase 3).**
- What went wrong: only headline values were compared, the report implied whole tables were, and the break-even table had no independent check.
- How it was identified: the owner asked for every column to be validated.
- Correction: every column and row is now compared.

**A live page showed a misleading number (Phase 8).**
- What went wrong: the existing "Rows removed" card computed raw minus clean rows. With real data that reads 14,607, which includes 10,005 refunds that were moved, not removed.
- How it was identified: visual review of screenshots; no automated test flagged it.
- Correction: the card now counts duplicate and test rows (4,602) and says so.

**Pages scrolled sideways on phones (Phase 8).**
- How it was identified: the browser test (4 of 36 checks failed).
- Correction: panels may shrink and wide tables scroll inside them.

## Human review still required

No independent human code review is recorded. The business definitions, the recommendation and the avoidability of store-night costs need sign-off by accountable people. The AI wrote both the code and its checks, so a shared misreading would not be caught.

**An ignore rule would have dropped source code from Git (Phase 12).**
- What went wrong: `data/` in `.gitignore` also matched `frontend/lib/data/`.
- How it was identified: packaging the submission from a clean copy.
- Correction: the rule is now `/data/`, and the final check lists what Git would commit.
