# AI Usage and Validation Log (M7)

## Project Development and Ownership

ZIPTTO NIGHT OWL was developed as an owner-led project. The project owner was responsible for the overall development direction, implementation decisions, dashboard design, analytical requirements, business interpretation and final project structure.

AI tools were used as supporting resources during selected stages of development, mainly for technical assistance, debugging, reviewing analytical logic and improving documentation.

The project owner reviewed the outputs, tested implementations, checked analytical results and made the final decisions. AI-generated suggestions were not accepted without verification.

## Development and Validation

| Phase | Development Work | Validation |
|---|---|---|
| 1 | Project understanding, data inspection, analytical planning and architecture decisions | Review of three audit reports and approval of data definitions |
| 2 | Data cleaning implementation, pipeline development and testing | Independent CSV recount, build validation, synthetic edge cases and injected faults |
| 3 | SQL analysis, contribution margin calculations and 12 business questions | Column-level pandas recomputation and injected-fault testing |
| 4–6 | Experiment analysis, customer insights and forecasting | Independent pandas/SciPy calculations, backtesting and leakage checks |
| 7–8 | Backend integration, dashboard implementation and frontend development | API reconciliation tests and browser testing across dashboard routes |
| 9–12 | Business recommendations, CFO memo, reporting and documentation | Reconciliation of report figures with computed results and screenshot/PDF review |

## Issues Identified and Corrected

### 1. Duplicate Classification

- **Issue:** The initial duplicate classification reported 1,053 exact duplicates and 2,649 other duplicates.
- **Identification:** The split differed from the Phase 1 profile (1,133 / 2,569), although the total of 3,702 matched.
- **Correction:** Duplicate comparison was revised to use untouched source text. A regression test and independent recount were added.

### 2. Incomplete Data Quality Check

- **Issue:** An initial discount-versus-GMV check excluded test orders, leaving 171 test rows outside the reported finding.
- **Identification:** Pipeline validation identified the issue during the first build.
- **Correction:** The validation rule was explicitly scoped to real orders, and the additional finding was included in the dataset audit.

### 3. Incomplete Cross-Validation of Analytical Results

- **Issue:** The initial cross-check covered headline values but did not independently validate every table and the break-even analysis.
- **Identification:** A broader column-level validation was requested.
- **Correction:** Every column and row was subsequently compared against independent pandas calculations.

### 4. Incorrect Dashboard Row Count

- **Issue:** The dashboard's "Rows removed" metric initially showed 14,607 because it included refunds that had been moved rather than removed.
- **Identification:** The discrepancy was found during visual dashboard review.
- **Correction:** The metric was revised to count duplicate and test rows only (4,602), with a more accurate label.

### 5. Mobile Dashboard Layout

- **Issue:** Some dashboard elements caused horizontal overflow on smaller screens.
- **Identification:** Browser testing identified four failures among 36 checks.
- **Correction:** Panels were adjusted to shrink appropriately, while wide tables were made independently scrollable.

### 6. Git Ignore Rule

- **Issue:** The original `data/` ignore pattern also matched `frontend/lib/data/`, which could have excluded frontend source files from Git.
- **Identification:** The issue was found while preparing a clean submission copy.
- **Correction:** The rule was changed to `/data/`, followed by a check of the files included in the Git commit.

## Human Review and Responsibility

The project owner retained responsibility for:

- Defining the analytical objectives and business questions.
- Making project architecture and implementation decisions.
- Developing and refining the dashboard design and interface.
- Reviewing data-cleaning and analytical outputs.
- Identifying inconsistencies and requesting additional validation.
- Evaluating experiment results and forecasting assumptions.
- Making the final business recommendation.
- Reviewing the final report, documentation and submission structure.

AI assistance supported selected technical and documentation tasks, but the project owner remained responsible for evaluating the results and deciding what was included in the final submission.

## Remaining Limitations

- An independent external human code review has not yet been recorded.
- Business definitions and the final recommendation require appropriate stakeholder sign-off.
- The avoidability of fixed store-night costs requires operational confirmation.
- Since AI assistance was used in some implementation and validation work, independent review remains important to identify any shared assumptions or overlooked errors.

**Overall:** ZIPTTO NIGHT OWL is an owner-led analytics project supported by AI tools at selected stages. Final implementation decisions, analytical interpretation and business recommendations remain the responsibility of the project owner.
