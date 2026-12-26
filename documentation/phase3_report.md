# Phase 3: Unit economics and completion report

All figures are since launch (28 Sep to 22 Nov 2026, 8 weeks) unless stated, on delivered orders. Twelve-question answers are in `business_questions.md`.

## 1. Headline

- **Night delivery has a negative contribution margin: −₹631,513 over 8 weeks, or −₹21.52 per order.** Day orders make ₹97.17.
- Night orders are positive before the store cost (₹48.71 each). The ₹2,060,800 of store-night cost turns them negative.
- All four cities are negative at night. Only 141 of 896 store-nights cover their ₹2,300.

This is the result under the current experiment mix (part of the night orders pay ₹0 delivery, part ₹25). It is not yet a go/no-go recommendation.

## 2. Method

`unit_cm = 0.22 × (gmv − discount) + delivery_fee − rider_cost(IST hour) − 7`

Night CM = sum of night `unit_cm` − ₹2,300 × every eligible store-night. Day CM = sum of day `unit_cm`. CM per order = segment CM / delivered orders. The refund-adjusted sensitivity (A1) also deducts the full refunded amount, attributed to the original order. It never enters the primary figure.

## 3. Night versus day

| Total | Night | Day |
|---|---|---|
| Delivered orders | 29,343 | 144,383 |
| GMV | ₹13,940,154 | ₹83,063,651 |
| Discounts | ₹318,079 | ₹1,693,107 |
| 22% goods margin | ₹2,996,857 | ₹17,901,520 |
| Delivery fees | ₹339,725 | ₹2,165,745 |
| Rider cost | ₹1,701,894 | ₹5,026,270 |
| Packaging | ₹205,401 | ₹1,010,681 |
| Margin before store cost | ₹1,429,287 | ₹14,030,314 |
| Night store cost | ₹2,060,800 | ₹0 |
| **Contribution margin (primary)** | −₹631,513 | ₹14,030,314 |
| Refunds (sensitivity only) | ₹378,998 | ₹1,503,783 |
| Refund-adjusted margin | −₹1,010,512 | ₹12,526,531 |

Per delivered order (costs shown as negatives; the last column is night's advantage or shortfall against day):

| Component | Night | Day | Night − day |
|---|---|---|---|
| Goods margin | ₹102.13 | ₹123.99 | −₹21.85 |
| Delivery fee | ₹11.58 | ₹15.00 | −₹3.42 |
| Rider cost | −₹58.00 | −₹34.81 | −₹23.19 |
| Packaging | −₹7.00 | −₹7.00 | ₹0.00 |
| Store cost | −₹70.23 | ₹0.00 | −₹70.23 |
| **CM per order** | −₹21.52 | ₹97.17 | −₹118.70 |
| Refund-adjusted CM per order | −₹34.44 | ₹86.76 | −₹121.20 |

Day margin carries no fixed store cost because the data supplies none for daytime, so the two are not like for like. Before store cost the comparison is ₹48.71 against ₹97.17.

## 4. Store-night cost allocation

- 16 night-enabled stores × 56 nights = 896 store-nights × ₹2,300 = ₹2,060,800.
- Each store-night's ₹2,300 is split equally over its delivered night orders. Cost on a night with no orders stays unallocated and still counts in city and total margin.
- Actual data: **0 zero-order store-nights**, so unallocated cost is ₹0. The empty-night path is tested synthetically.
- Delivered orders per store-night: minimum 10, median 31, maximum 66.
- `store_night.csv` lists every store-night with its orders, cost per order and margin. With refunds deducted, 49 store-nights cover their cost.

## 5. By city

| City | Segment | Orders | Before store cost | Store cost | CM | CM / order | Refund-adj. / order |
|---|---|---|---|---|---|---|---|
| Bengaluru | night | 10,070 | ₹497,384 | ₹515,200 | −₹17,816 | −₹1.77 | −₹15.06 |
| Bengaluru | day | 48,679 | ₹4,721,095 | ₹0 | ₹4,721,095 | ₹96.98 | ₹86.48 |
| Gurugram | night | 5,239 | ₹249,820 | ₹515,200 | −₹265,380 | −₹50.65 | −₹63.53 |
| Gurugram | day | 25,770 | ₹2,515,802 | ₹0 | ₹2,515,802 | ₹97.63 | ₹87.27 |
| Hyderabad | night | 5,061 | ₹251,304 | ₹515,200 | −₹263,896 | −₹52.14 | −₹63.64 |
| Hyderabad | day | 25,581 | ₹2,484,849 | ₹0 | ₹2,484,849 | ₹97.14 | ₹87.01 |
| Mumbai | night | 8,973 | ₹430,778 | ₹515,200 | −₹84,422 | −₹9.41 | −₹22.73 |
| Mumbai | day | 44,353 | ₹4,308,567 | ₹0 | ₹4,308,567 | ₹97.14 | ₹86.62 |

### Break-even volume

| City | Night margin per order before store cost | Orders per store-night to break even | Actual |
|---|---|---|---|
| Bengaluru | ₹49.39 | 46.6 | 45.0 |
| Gurugram | ₹47.68 | 48.2 | 23.4 |
| Hyderabad | ₹49.65 | 46.3 | 22.6 |
| Mumbai | ₹48.01 | 47.9 | 40.1 |

This holds order margin fixed at what was observed. It is arithmetic, not a demand forecast.

## 6. By hour (IST)

| Hour | Segment | Orders | Before store cost | Store cost / order | CM / order | Refund-adj. |
|---|---|---|---|---|---|---|
| 00 | night | 12,281 | ₹48.85 | ₹70.09 | −₹21.24 | −₹34.55 |
| 01 | night | 8,796 | ₹48.20 | ₹70.04 | −₹21.84 | −₹33.52 |
| 02 | night | 5,303 | ₹48.93 | ₹70.49 | −₹21.55 | −₹34.12 |
| 03 | night | 2,963 | ₹49.24 | ₹70.92 | −₹21.68 | −₹37.23 |
| 06 | day | 1,407 | ₹98.63 | ₹0.00 | ₹98.63 | ₹90.07 |
| 07 | day | 2,922 | ₹98.36 | ₹0.00 | ₹98.36 | ₹88.41 |
| 08 | day | 4,297 | ₹97.03 | ₹0.00 | ₹97.03 | ₹85.26 |
| 09 | day | 5,903 | ₹97.52 | ₹0.00 | ₹97.52 | ₹85.93 |
| 10 | day | 7,253 | ₹97.69 | ₹0.00 | ₹97.69 | ₹86.78 |
| 11 | day | 8,763 | ₹97.49 | ₹0.00 | ₹97.49 | ₹87.27 |
| 12 | day | 8,742 | ₹99.32 | ₹0.00 | ₹99.32 | ₹88.80 |
| 13 | day | 7,191 | ₹98.96 | ₹0.00 | ₹98.96 | ₹87.60 |
| 14 | day | 7,345 | ₹98.88 | ₹0.00 | ₹98.88 | ₹88.45 |
| 15 | day | 7,226 | ₹98.26 | ₹0.00 | ₹98.26 | ₹87.28 |
| 16 | day | 8,931 | ₹98.89 | ₹0.00 | ₹98.89 | ₹89.64 |
| 17 | day | 10,199 | ₹96.62 | ₹0.00 | ₹96.62 | ₹86.78 |
| 18 | day | 11,572 | ₹96.79 | ₹0.00 | ₹96.79 | ₹86.22 |
| 19 | day | 13,255 | ₹97.79 | ₹0.00 | ₹97.79 | ₹87.12 |
| 20 | day | 13,008 | ₹98.04 | ₹0.00 | ₹98.04 | ₹88.82 |
| 21 | day | 11,713 | ₹98.44 | ₹0.00 | ₹98.44 | ₹87.94 |
| 22 | day | 8,833 | ₹89.63 | ₹0.00 | ₹89.63 | ₹78.85 |
| 23 | day | 5,823 | ₹90.62 | ₹0.00 | ₹90.62 | ₹80.22 |

Hours 04 and 05 have no orders. Store cost is a per-night charge, so its split across the four night hours is an allocation convention, not a measured hourly cost.

### City × night hour, CM per order

| City | 00 | 01 | 02 | 03 |
|---|---|---|---|---|
| Bengaluru | −₹1.42 | −₹2.66 | −₹1.03 | −₹1.88 |
| Gurugram | −₹51.21 | −₹50.70 | −₹50.17 | −₹49.27 |
| Hyderabad | −₹52.16 | −₹52.90 | −₹50.72 | −₹52.47 |
| Mumbai | −₹9.23 | −₹9.40 | −₹10.43 | −₹8.35 |

The full 24-hour grid is in `city_hour.csv`.

## 7. By week (launch is week 9)

| Week | Night orders | Night CM | Night CM / order | Day orders | Day CM / order |
|---|---|---|---|---|---|
| 1 | — | — | — | 17,931 | ₹97.35 |
| 2 | — | — | — | 17,841 | ₹97.18 |
| 3 | — | — | — | 17,889 | ₹97.65 |
| 4 | — | — | — | 17,993 | ₹96.90 |
| 5 | — | — | — | 17,958 | ₹97.57 |
| 6 | — | — | — | 17,813 | ₹97.70 |
| 7 | — | — | — | 17,698 | ₹97.97 |
| 8 | — | — | — | 18,132 | ₹97.51 |
| 9 | 3,946 | −₹74,807 | −₹18.96 | 18,008 | ₹97.61 |
| 10 | 3,766 | −₹71,907 | −₹19.09 | 18,143 | ₹97.11 |
| 11 | 3,791 | −₹73,619 | −₹19.42 | 18,177 | ₹96.82 |
| 12 | 3,560 | −₹84,808 | −₹23.82 | 18,097 | ₹97.22 |
| 13 | 3,538 | −₹83,929 | −₹23.72 | 17,884 | ₹96.86 |
| 14 | 3,637 | −₹77,843 | −₹21.40 | 18,157 | ₹96.60 |
| 15 | 3,567 | −₹84,180 | −₹23.60 | 17,981 | ₹97.97 |
| 16 | 3,538 | −₹80,420 | −₹22.73 | 17,936 | ₹97.21 |

## 8. Validation

- `crosscheck.py` rebuilds all 12 result tables and all 7 economics tables (including break-even) from the raw ZIP in Pandas, and every column and row is compared (relative tolerance 1e-9, absolute 1e-6). It shares the same definitions, so it cannot detect a misread definition.
- City, week and hour tables add up to segment totals; allocated plus unallocated store cost equals total cost.
- Current test results are in the tests in `backend/tests`.

## 9. Unresolved assumptions and open items

1. **Night delivery fees blend both arms** (average ₹11.58). Margin by arm and by pricing policy is in `results_and_findings.md`.
2. **The ₹2,300 is taken as incremental and avoidable**, as the cost sheet applies it. The data cannot show whether closing nights would save all of it.
3. **Shift from day to night** shows no detectable change in day orders between arms, but that tests free delivery, not the launch itself.
4. **No other night costs** (support, wastage, payment fees) are supplied, so none are included.
