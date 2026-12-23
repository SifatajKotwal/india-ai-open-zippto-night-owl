# Analysis plan

## 1. Data quality
Profile every table before calculating results. Record each issue, rows affected, the fix and counts before and after: duplicates, city spellings, UTC and IST mixed timestamps, refunds as negative rows and test orders.

## 2. Twelve business questions
Answer each question on cleaned, delivered orders using the brief definitions. Keep the query beside each answer so the report and repository match exactly.

## 3. Unit economics
Build contribution margin per order from net revenue after discounts, minus rider cost, packaging and night store cost. Include night-enabled store-nights with no orders. Compare night and day by city and hour band.

## 4. Experiment readout
Compare free-delivery and control users on conversion, frequency, average order value and margin. Check randomisation balance, report confidence intervals and significance, and test whether the effect fades over weeks (novelty effect).

## 5. Dashboard and CFO memo
Publish a no-login dashboard filtered by city, hour band, week and experiment group. Finish with a one-page CFO memo: the decision, three pieces of evidence and the risks.

## 6. AI judgment log
Record where AI helped, how each output was checked against the data, and at least one place where AI was wrong and how it was caught.
