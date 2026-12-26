# Zippto Night Owl: Cleaning pipeline report

Scope: cleaning, the analytics layer and tests. **No business metrics, margins or experiment outcomes have been computed, and there are no API endpoints.**

## 1. Result

The build succeeded, all 16 build-time validations passed, and 41 of 41 tests passed (none skipped).

| Destination | Rows |
|---|---|
| `raw.orders` (source, all text) | 340,249 |
| `clean.orders` | 325,642 (316,981 delivered, 8,661 cancelled) |
| `clean.refunds` | 10,005 |
| `audit.rejects` | 4,602 |

325,642 + 10,005 + 4,602 = 340,249. Each raw row lands in exactly one of the three.

## 2. Cleaning rules and impact

Rules run in this order. "Affected" counts rows touched at that step.

| ID | Rule | Affected | Removed | Order rows after |
|---|---|---|---|---|
| R01 | Parse types and validate domains | 340,249 | 0 | 340,249 |
| R02 | `legacy_pos` timestamps: UTC to IST (+05:30) | 102,224 | 0 | 340,249 |
| R03 | Map 13 city spellings to 4 cities | 102,359 | 0 | 340,249 |
| R04 | Remove exact duplicates (all 15 source fields identical) | 1,133 | 1,133 | 339,116 |
| R05 | Remove other duplicates of an `order_id` | 2,569 | 2,569 | 336,547 |
| R06 | Remove test orders (after deduplication, A5) | 900 | 900 | 335,647 |
| R07 | Move refunds to `clean.refunds` | 10,005 | 0 | 325,642 |
| R08 | Refunds take the original order's date, segment and city | 10,005 | 0 | 325,642 |
| F01 | Flag: refund exceeds GMV net of discount (kept) | 275 | 0 | |
| F02 | Flag: full refund, order stays delivered (A2) | 66 | 0 | |
| F03 | Flag: refund dated after 22 Nov, attributed to its order | 36 | 0 | |

**R02.** 97,186 clean orders exist only in `legacy_pos`. Without conversion, 16,043 of them would get the wrong night/day label and 9,142 the wrong date.

**R03.** Non-canonical rows: Bengaluru 34,703 (`bengaluru `, `Bangalore`, `BLR`); Mumbai 31,264 (`Bombay`, `mumbai`); Gurugram 18,316 (`Gurgaon`, `gurugram`); Hyderabad 18,076 (`hyderabad `, `Hyd`).

**R04/R05.** 3,702 excess rows in total (Q10, A5). By status: 3,477 delivered, 102 cancelled, 123 refund. Of the 2,569 in R05, 1,022 come from the same source and differ only in city spelling; 1,547 are app/legacy pairs. Copies must agree on every normalised field or the build stops. The `app` copy is kept, otherwise the first row. Kept rows record `raw_copies` and `source_systems_seen`.

**R06.** 870 delivered and 30 cancelled. All three test markers must agree.

**R07/R08.** The link is the refund `order_id` without `-R`. The build stops on an orphan, a second refund, a non-delivered original, a mismatched customer, store, rider or city, an amount above GMV, or a refund earlier than its order.

## 3. Rejects log

`rejects.csv` (also `audit.rejects`) has one line per removed row: its raw row number (first data row = 1), reason, the row number kept in its place, and all 15 source fields verbatim.

| Reason | Delivered | Cancelled | Refund | Total |
|---|---|---|---|---|
| `exact_duplicate` | 1,053 | 38 | 42 | 1,133 |
| `representation_duplicate` | 2,424 | 64 | 81 | 2,569 |
| `test_order` | 870 | 30 | 0 | 900 |

Refunds moved to their own table are not rejects.

## 4. Verification

**Timestamps.** Every app/legacy duplicate pair matches to the second after conversion, and none matches without it. Synthetic tests cover 23:59:59, 00:00, 03:59:59 and 04:00 IST and the launch instant.

**Refund attribution.** Every refund is stamped exactly 360 minutes after its order. Using the refund's own time would mislabel night/day for 4,303 refunds and move 33 across the launch boundary. Stored segments equal the original order's in all 10,005 cases. The refund's own time is kept in `refunded_at_ist`.

**Store-nights.** `mart.store_night` has 896 rows (16 stores × 56 nights) costing ₹2,060,800. No real store-night has zero delivered orders. A synthetic test confirms an empty night keeps its ₹2,300 as `unallocated_cost`, and that allocated plus unallocated cost equals total cost.

**Independent recount.** A second reader using only Python's `csv` module reproduces the raw, duplicate, UTC, test, delivered, cancelled and refund counts and the refund total.

**Reproducibility and safety.** Two builds give matching table fingerprints. The ZIP hash is checked before and after. A failed validation publishes no database.

**Do the tests catch errors?** Five faults were injected one at a time, and each made the suite fail: no UTC conversion, night ending at 05:00, refunds using their own time, empty store-nights dropped, and cancelled orders charged. The 05:00 fault is caught only by a synthetic test, because no real orders fall in hour 4.

## 5. Analytics layer

| Table | Contents |
|---|---|
| `mart.orders` | 325,642 clean orders with refund amount, store night flag, experiment arm, and rider and packaging cost inputs (zero unless delivered, A3) |
| `mart.store_night` | 896 store-nights with order counts and store cost |
| `mart.experiment_user` | All 42,000 assigned users, including those with no orders |

Contribution margin is not calculated. It belongs to the next phase.

## 6. Found while building

- **171 test rows (168 orders) have a discount larger than their ₹1 GMV.** The Phase 1 audit missed this because its check excluded test rows. The discount-within-GMV rule now applies to real orders, and these rows are removed by R06.
- **A duplicate-classification bug**, caught and fixed before release (see `ai_usage_log.md`).

## 7. For the next phase

- A1: the refund-adjusted sensitivity will deduct the full refunded amount, including the 275 cases above net value.
- The official M1–M7 rubric is still unavailable.
- Frontend fixes (A15) are not applied yet.
