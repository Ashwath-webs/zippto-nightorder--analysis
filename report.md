# Zippto Night Owl — decision report

## CFO memo
**Decision: retain night delivery only with immediate changes to pricing, basket size and store-level economics. Do not extend the free-delivery offer as currently structured.** Night orders lose ₹24.36 each versus ₹94.88 contribution on day orders. The free-delivery group placed 14.85% more night orders per assigned customer, but average margin per order fell from −₹11.17 to −₹35.74 and margin per assigned customer fell from −₹7.26 to −₹26.69. Night AOV is ₹475.08 versus ₹575.30 by day. Prioritise minimum basket thresholds, delivery fees and city/store-level pilots; monitor incremental demand, repeat and contribution. Risks: synthetic data, short eight-week post-launch period, order-level correlation and refund accounting assumptions.

## Data quality
340,249 raw rows; 102,224 UTC rows (all legacy_pos; all app rows local IST). Added 330 minutes to UTC rows. Removed 3,702 duplicate order rows by order_id, retaining app rows first; 1,133 were exact raw duplicates, and duplicate IDs had no conflicts in core transaction fields after normalisation. 917 raw test rows; 900 after deduplication. Normalised 102,359 city alias/whitespace rows to Bengaluru, Mumbai, Gurugram and Hyderabad. Clean output: 316,981 delivered, 10,005 refund, 8,661 cancelled. Promo code missing on 277,075 clean rows; treated as no recorded promo, not imputed. Delivered minutes missing only for cancelled/refunded rows. All refund IDs linked to delivered orders; refund amount is positive magnitude of negative refund GMV. Original data retained.

## Answers and query definitions
See queries.sql for Q1–Q9 and Q12; audit_results.csv for Q10–Q11. The SQL uses cleaned CSV views.

| Q | Answer |
|---|---|
|1|316,981|
|2|Bengaluru ₹32,123,771.74; Mumbai ₹29,164,027.49; Gurugram ₹17,017,372.66; Hyderabad ₹16,815,852.52|
|3|16.89%|
|4|Night ₹475.08; day ₹575.30|
|5|Night 80.31%; day 66.58%|
|6|Night −₹24.36; day ₹94.88|
|7|Hyderabad, −₹54.67 per night order|
|8|85.72%|
|9|Night 2.72%; day 1.81%|
|10|3,702|
|11|102,224|
|12|Free 0.7467; control 0.6501; lift 14.85%|

## Unit economics
Net revenue = 22% × (GMV − discount − refund) + delivery fee. Contribution = net revenue − hourly rider cost − ₹7 packaging − allocated night store cost. Store cost ₹2,300 for each enabled store-night, divided among delivered orders at that store-night; 16 stores × 56 nights = 896 store-nights, zero empty nights in this dataset. Night contribution by city: Bengaluru −₹4.69, Mumbai −₹12.34, Gurugram −₹53.49, Hyderabad −₹54.67 per order. Day margin excludes night fixed costs. Refunds assigned to original order, not refund timestamp. Night window is 00:00–03:59:59 IST. Launch 28 Sep 2026.

## Experiment
42,000 assigned users: 21,098 free, 20,902 control. City balance chi-square p=0.492; no detected imbalance on city (not proof of randomisation). Night orders/user: 0.7467 vs 0.6501, difference 0.0966, 95% CI [0.0670, 0.1262], p=1.64e-10. Night conversion 21.53% vs 21.18%, difference 0.35 percentage points, 95% CI [−0.43, 1.14], p=0.377. AOV ₹475.54 vs ₹474.54; margin/order −₹35.74 vs −₹11.17; margin/assigned user −₹26.69 vs −₹7.26. Frequency lift statistically significant using user-level counts; AOV and margin are descriptive, not formally tested here. Weekly order counts (control/free): 1659/2287, 1649/2117, 1779/2012, 1652/1908, 1675/1863, 1703/1934, 1711/1856, 1761/1777. The gap narrows; possible novelty, not proven.

## Bonus: night-to-day behaviour
Among 8,968 customers with night orders, mean daytime orders/customer 3.439, daytime GMV/customer ₹1,976.54, daytime active share 86.31%. Among 33,032 without night orders: 3.437, ₹1,978.02 and 86.62%. No meaningful evidence of additional daytime activity in this descriptive comparison. Equal post-launch observation window; no causal interpretation, and exposure/selection bias remains possible.

## AI judgement
AI-assisted code and audit checks; all numerical outputs verified by executable scripts. Initial city mapping failed because of trailing spaces; inspection of raw unique values revealed the issue and correction merged six labels into four cities. Initial store-night calendar mistakenly included a refund-only date after the final delivered order; corrected to the final delivery date. Do not present these as causal conclusions or claim independent verification beyond the included checks.


## Reproducibility note
The dashboard data includes allocated store-night costs. DuckDB is required for queries.sql. The dashboard was syntax-checked locally but has not been deployed.
