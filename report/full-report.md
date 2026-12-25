# Zippto Night Owl: are late-night orders making or losing money?

India AI Open Round 2 report by Sifataj Kotwal, Data Analyst (Build level).

Zippto launched midnight to 4 AM delivery in four cities on 28 September 2026 and waived the delivery fee for a random half of users. The CFO thinks night orders lose money. The growth team thinks night delivery builds a habit. This report settles the question with the data.

Night means orders placed between 00:00 and 04:00 IST. Since launch means orders placed on or after 28 September 2026, 00:00 IST. All answers use cleaned, delivered orders. The cleaning steps are in `notebooks/01_data_cleaning_and_answers.ipynb`, the queries are in `sql/12_business_questions.sql` the full data quality log is in `docs/data-quality-log.md` and the AI judgment log is in `docs/ai-judgment-log.md`.

## Recommendation

Night delivery should not be closed in every city. It should also not continue in the same way in every city.

My decision is:

1. Keep night delivery in Bengaluru and Mumbai.
2. Reduce night stores from 4 to 2 in Hyderabad, and from 4 to 2 in Gurugram.
3. Stop blanket free delivery for everyone. Replace it with a small targeted test: free delivery only on a new night user's first 3 night orders within 14 days of their first night order, with a minimum basket of Rs 499, in one city at a time starting with Bengaluru. Measure margin per assigned user against a control group for 4 weeks. Continue only if margin per assigned user is not worse than control and repeat rate improves. Otherwise stop it fully.

The reason is simple. Night orders lose Rs 21.52 per order overall, but the loss is not equal in every city. Bengaluru loses only Rs 1.77 per night order and is close to break-even. Hyderabad loses Rs 52.14 and Gurugram loses Rs 50.65. The main problem is low orders per store in the weak cities, not low order value. Free delivery helped in the first weeks, but by week 8 the lift had faded to about zero, so giving the fee away permanently does not make sense.

The one-page CFO memo is at the end of this report and also in `report/cfo-memo.md`.

### Key numbers

| Measure | Result |
|---|---|
| Night margin per order | Rs -21.52 |
| Day margin per order | Rs 97.17 |
| Best night city | Bengaluru, Rs -1.77 per order |
| Weakest night cities | Hyderabad Rs -52.14, Gurugram Rs -50.65 per order |
| Break-even level | About 47 orders per store-night |
| Free delivery lift | 36.57% in week 1, -0.03% in week 8 |
| Night repeat rate | 85.72% |

## Data quality summary

Raw orders had 340,249 rows. I checked the data before calculating any answers.

| Issue | Rows affected | Fix |
|---|---:|---|
| Duplicate order rows | 3,702 | Kept one row per order_id. Only 1,133 were exact duplicates. The other copies had a different city spelling or time format, but the order details were the same after fixing city and time. |
| Test orders | 917 raw rows, 900 left after duplicate removal | Removed all. All were for customer C_TEST_QA with GMV of Rs 1. |
| City spellings | 102,359 rows, 13 raw values | Mapped to 4 cities. Bangalore and BLR became Bengaluru, Bombay became Mumbai, Gurgaon became Gurugram and Hyd became Hyderabad. Extra spaces were also removed. |
| UTC and IST mixed | 102,224 rows | All legacy_pos rows had UTC time ending with Z. I converted them to IST by adding 5 hours 30 minutes. App rows were already in IST. This matters because night starts at midnight. |
| Refunds as negative rows | 10,128 raw rows, 10,005 after cleaning | Refund order_id ends with -R. I removed -R and joined each refund to the original delivered order. Every refund matched an original order. |
| Refund time trap | All 10,005 clean refunds | Every refund row time was exactly 6 hours after the original order. Using the refund row time would make night refunds look like morning day refunds. So I counted each refund with the original order city, night or day group and launch date. |
| Cancelled orders | 8,661 clean rows | Kept out of delivered order answers, as the brief says. |
| Missing delivered minutes | 18,921 raw rows | All missing values were in cancelled or refunded rows. Delivered rows had none missing, so on-time percentage uses all delivered orders. |

Row count check: 340,249 raw rows, minus 3,702 duplicates, minus 900 remaining test rows, gives 335,647 clean rows. That is 316,981 delivered, 10,005 refunds and 8,661 cancelled. The counts add up.

One rule is used everywhere in the notebook, SQL and this report: a refund is counted with its original order. This changes net GMV since launch by Rs 13,216 compared with using the refund row date, because some refunds were recorded after launch for orders placed before launch. I did not count those in since-launch net GMV because the original order was before launch.

## Answer table: the 12 business questions

The query for each answer is in `sql/12_business_questions.sql`. The same numbers come out of the notebook.

| # | Question | Answer |
|---|---|---|
| 1 | Delivered orders after cleaning, all 16 weeks | 316,981 |
| 2 | Net GMV by city since launch, ranked | Bengaluru Rs 3,21,23,771.74; Mumbai Rs 2,91,64,027.49; Gurugram Rs 1,70,17,372.66; Hyderabad Rs 1,68,15,852.52 |
| 3 | Share of orders since launch that are night orders | 29,343 of 173,726, which is 16.89% |
| 4 | Average order value since launch | Night Rs 475.08, day Rs 575.30 |
| 5 | On-time percentage since launch | Night 80.31%, day 66.58% |
| 6 | Contribution margin per order since launch | Night Rs -21.52, day Rs 97.17 |
| 7 | City with the most negative margin per night order | Hyderabad, Rs -52.14 per night order |
| 8 | Night repeat rate | 7,687 of 8,968 night customers placed 2 or more night orders, which is 85.72% |
| 9 | Refund rate since launch | Night 2.72% of GMV, day 1.81% of GMV |
| 10 | Duplicate order rows removed | 3,702 |
| 11 | Raw rows with UTC timestamps | 102,224 |
| 12 | Experiment: night orders per assigned user | Free delivery 15,754 orders / 21,098 users = 0.7467. Control 13,589 / 20,902 = 0.6501. Lift 14.85% |

## Unit economics

Net revenue per order is 22% of (GMV minus discount) plus the delivery fee. From net revenue I subtract rider cost and packaging cost of Rs 7 per order. For night orders I also subtract night store cost. Each night store costs Rs 2,300 per night. There are 16 night stores and 56 nights since launch, so total night store cost is Rs 20,60,800. I charged all 56 nights for every night store, including any store-night with no orders. In this data every store-night had at least 10 orders, so that rule does not change the number here, but it is the correct way to count a fixed cost.

Night orders are not margin-positive. The build-up per night order is: net revenue Rs 113.71, minus rider cost Rs 58, minus packaging Rs 7, minus store cost Rs 70.23, gives Rs -21.52. Day orders make Rs 97.17 per order. Total night contribution since launch is about Rs -6.32 lakh in 8 weeks.

### By city, night orders since launch

| City | Night orders | AOV (Rs) | Margin before store cost (Rs/order) | Store cost (Rs/order) | Margin (Rs/order) | Orders per store-night | Break-even orders per store-night |
|---|---:|---:|---:|---:|---:|---:|---:|
| Bengaluru | 10,070 | 477.32 | 49.39 | 51.16 | -1.77 | 44.96 | 46.57 |
| Mumbai | 8,973 | 472.94 | 48.01 | 57.42 | -9.41 | 40.06 | 47.91 |
| Gurugram | 5,239 | 471.39 | 47.68 | 98.34 | -50.65 | 23.39 | 48.23 |
| Hyderabad | 5,061 | 478.21 | 49.65 | 101.80 | -52.14 | 22.59 | 46.32 |

Break-even orders per store-night is Rs 2,300 divided by margin before store cost. It shows how many orders one store needs in a night to cover its fixed cost. Overall a night store needs about 47 orders a night. Bengaluru does about 45, so it is close. Hyderabad and Gurugram do only about 23, so the fixed cost per order becomes very high.

This is the key point. Night AOV is similar in all four cities, between Rs 471.39 and Rs 478.21. Customers are not spending less in Hyderabad. The problem is that the same 4 stores are open for half the orders. Day margin is healthy in every city, between Rs 96.98 and Rs 97.63 per order, so this is a night store density problem, not a city problem.

If Hyderabad and Gurugram run 2 night stores instead of 4 and total orders stay the same, store cost per order halves. Margin improves to about Rs -1.24 per order in Hyderabad and Rs -1.49 in Gurugram, and orders per store-night rise to about 45 and 47, close to Bengaluru today. This is a simple check. It assumes customers still order when their nearest night store changes, which is why delivery time and repeat rate must be watched after the change.

### By hour band, since launch

| Hour band | Orders | AOV (Rs) | Net revenue (Rs/order) | Rider cost (Rs/order) | Margin (Rs/order) | On-time % |
|---|---:|---:|---:|---:|---:|---:|
| 00-04 Night | 29,343 | 475.08 | 113.71 | 58.00 | -21.52 | 80.31% |
| 04-12 Morning | 30,545 | 573.51 | 138.61 | 34.00 | 97.61 | 66.46% |
| 12-18 Afternoon | 49,634 | 577.25 | 139.42 | 34.00 | 98.42 | 66.91% |
| 18-24 Evening | 64,204 | 574.64 | 138.83 | 35.83 | 96.00 | 66.39% |

Night margin is negative in the full 00-04 band. Inside the night, orders fall every hour: 12,281 orders in the 00 hour, 8,796 at 01, 5,303 at 02 and 2,963 at 03. Margin before store cost is similar in each night hour, between Rs 48.20 and Rs 49.24, so no single night hour is the problem. The store cost is spread over fewer orders as the night goes on. Night on-time performance is actually better than day, 80.31% against 66.58%, so service quality at night is not the issue.

## Experiment readout: free delivery versus control

Every assigned user stays in the denominator, including users who never ordered at night. This is the correct way to read the experiment, because dropping non-orderers would make both groups look better than they are.

### Was the randomisation clean?

Yes. 21,098 users were assigned to free delivery and 20,902 to control. City shares were close in both groups. Bengaluru was 34.39% of the free delivery group and 34.06% of control. Mumbai was 30.27% and 29.92%. Gurugram was 17.67% and 18.17%. Hyderabad was 17.67% and 17.85%. Before launch, free delivery users placed 3.408 orders per user and control users placed 3.414. The two groups looked the same before the experiment started.

There was also no contamination. Every free delivery night order had a delivery fee of Rs 0. Every control night order had a fee of Rs 25. Day orders paid Rs 15 in both groups. The treatment was applied as assigned.

### Effect on orders

Free delivery users placed 0.7467 night orders per assigned user. Control users placed 0.6501. The difference is 0.0966 orders per user, a lift of 14.85%. The 95% confidence interval for the difference is 0.067 to 0.126, and the z value is 6.39. The overall difference is real and not just noise.

But the lift did not come from new users. The share of users who placed at least one night order was 21.53% with free delivery and 21.18% in control. That is almost the same. The lift came from existing night users ordering more often. Among users who ordered at night, free delivery users placed 3.47 night orders and control users placed 3.07. So free delivery did not create many new night customers. It made the same customers order more for a while.

### Novelty effect

The weekly lift tells the real story.

| Week since launch | Free delivery orders per user | Control orders per user | Lift |
|---|---:|---:|---:|
| 1 | 0.1084 | 0.0794 | 36.57% |
| 2 | 0.1003 | 0.0789 | 27.19% |
| 3 | 0.0954 | 0.0851 | 12.05% |
| 4 | 0.0904 | 0.0790 | 14.42% |
| 5 | 0.0883 | 0.0801 | 10.19% |
| 6 | 0.0917 | 0.0815 | 12.51% |
| 7 | 0.0880 | 0.0819 | 7.47% |
| 8 | 0.0842 | 0.0843 | -0.03% |

Lift was 36.57% in week 1 and fell to -0.03% in week 8. By week 8, free delivery was buying no extra orders. This looks like a novelty effect. Users tried it because it was new and free, then went back to normal behaviour.

### AOV and margin

AOV was almost the same in both groups: Rs 475.54 with free delivery and Rs 474.54 in control. Free delivery did not make baskets bigger.

Margin before store cost was Rs 37.26 per night order with free delivery and Rs 61.99 in control. The gap is almost exactly the Rs 25 delivery fee. Per assigned user, night contribution before store cost was Rs 27.82 in the free delivery group and Rs 40.30 in control. So free delivery destroyed about Rs 12.48 per assigned user over 8 weeks, even though it produced more orders. More orders at a lower margin per order still left less money.

On-time performance was the same in both groups, 80.36% with free delivery and 80.26% in control, so free delivery did not hurt or help service quality.

### Could this result be wrong?

The overall lift is statistically clear, but three things limit what we can claim. First, the lift faded to zero by week 8, so the 8-week average lift of 14.85% overstates what free delivery would do if it continued. Second, conversion barely moved, so we cannot claim free delivery built a new habit. Third, the experiment ran in the launch period, when night delivery itself was new. A later test, after night delivery is normal, could give a smaller lift. That is why my recommendation is to stop blanket free delivery and run only a small targeted test. The reason is clear from the experiment. Lift faded to zero by week 8. Conversion barely moved, 21.53% against 21.18%, so free delivery did not bring many new night users. The lift came from existing users ordering more. Margin per assigned user was worse with free delivery, Rs 27.82 against Rs 40.30 in control. Repeat rate is already 85.72%, so the habit exists without a subsidy. Three orders are enough to test habit formation without paying for orders that would happen anyway, and the Rs 499 minimum basket protects order value, since night AOV is Rs 475.08. Stop blanket free delivery for everyone. Replace it with a small targeted test: free delivery only on a new night user's first 3 night orders within 14 days of their first night order, with a minimum basket of Rs 499, in one city at a time starting with Bengaluru. Measure margin per assigned user against a control group for 4 weeks. Continue only if margin per assigned user is not worse than control and repeat rate improves. Otherwise stop it fully.

## Bonus checks

Two bonus checks are in `notebooks/02_bonus_halo_and_forecast.ipynb`.

First, do night users order more during the day? Night adopters placed 3.439 day orders per user since launch. Non-adopters placed 3.437. There is no daytime halo. Free delivery users placed 3.454 day orders per user and control users placed 3.421, a difference of only 0.033. The growth team habit claim is not supported by this data.

Second, a simple 4-week night demand forecast by city. I tested the method on held-out weeks first. A 2-week moving average predicted weeks 5 to 8 with an average error of 3.67% across cities, better than a 4-week moving average at 5.46% and a trend line at 9.50%. Using the last 2 weeks, expected night demand is about 3,552 orders per week in total: Bengaluru about 1,198, Mumbai about 1,110, Gurugram about 640 and Hyderabad about 604 per week. Demand is flat to slightly down after the launch weeks, so store planning should not assume growth.

## Risks and next checks

Night customers do come back. The repeat rate is 85.72%. Closing night delivery fully can lose these regular users, which is why I am not recommending a full shutdown.

There are three risks in my decision. First, reducing stores in Hyderabad and Gurugram can increase delivery distance and delivery time. Orders, on-time percentage and repeat rate should be tracked every week after the change. If orders fall a lot, the saving will be smaller than my simple check. Second, night refund rate is 2.72% of GMV, higher than the day rate of 1.81%. This needs a separate quality check. Third, the forecast assumes demand stays flat. If demand grows, Bengaluru and Mumbai will cross break-even on their own, and the weak cities may need their stores back.

Next checks after the change, reviewed after 4 weeks: orders per store-night against the break-even level of about 47, margin per night order by city, on-time percentage, repeat rate and refund rate. Stop blanket free delivery for everyone. Replace it with a small targeted test: free delivery only on a new night user's first 3 night orders within 14 days of their first night order, with a minimum basket of Rs 499, in one city at a time starting with Bengaluru. Measure margin per assigned user against a control group for 4 weeks. Continue only if margin per assigned user is not worse than control and repeat rate improves. Otherwise stop it fully.

## CFO memo (1 page)

**To:** Chief Financial Officer, Zippto

**From:** Sifataj Kotwal

**Subject:** Keep night delivery city by city, reduce weak city stores and do not make free delivery permanent

### Decision

My decision is to keep night delivery in Bengaluru and Mumbai. Reduce night stores from 4 to 2 in Hyderabad, and from 4 to 2 in Gurugram. Stop blanket free delivery for everyone. Replace it with a small targeted test: free delivery only on a new night user's first 3 night orders within 14 days of their first night order, with a minimum basket of Rs 499, in one city at a time starting with Bengaluru. Measure margin per assigned user against a control group for 4 weeks. Continue only if margin per assigned user is not worse than control and repeat rate improves. Otherwise stop it fully.

### Why

**1. Night orders lose money overall but the loss is not equal in every city.**

Since launch on 28 September 2026, Zippto delivered 29,343 night orders. Contribution margin was Rs -21.52 per night order. Day orders made Rs 97.17 per order in the same period. Total night contribution was about Rs -6.32 lakh in 8 weeks.

Bengaluru lost only Rs -1.77 per night order, so it is close to break-even. Mumbai lost Rs -9.41 per order. Hyderabad lost Rs -52.14 per order and Gurugram lost Rs -50.65 per order. A single decision for all cities would close a near break-even city and keep the weakest cities unchanged. That is why the decision should be city by city.

**2. The main problem is low orders per store, not low order value.**

Night AOV was Rs 475.08 and day AOV was Rs 575.30. City night AOV was similar in all four cities, between Rs 471.39 and Rs 478.21. The big difference was demand per store. Bengaluru did 44.96 orders per store-night. Mumbai did 40.06. Gurugram did only 23.39 and Hyderabad did only 22.59.

Each night store costs Rs 2,300 per night. With few orders, this fixed cost becomes Rs 101.80 per order in Hyderabad and Rs 98.34 per order in Gurugram. In Bengaluru it is Rs 51.16 per order.

If Hyderabad and Gurugram run 2 night stores instead of 4 and total orders stay the same, orders per store-night rise to 45.19 in Hyderabad and 46.78 in Gurugram. That level is close to Bengaluru today. Margin improves to about Rs -1.24 per order in Hyderabad and Rs -1.49 per order in Gurugram. This is a simple check, so we must watch whether customers still order when their nearest night store changes.

**3. Free delivery helped at first but the lift faded to zero.**

Over 8 weeks, the free delivery group placed 0.7467 night orders per assigned user. The control group placed 0.6501. The lift was 14.85%. This overall lift looks strong but the weekly result tells a different story. Lift was 36.57% in week 1, 12.05% in week 3, 7.47% in week 7 and -0.03% in week 8.

AOV was almost the same in both groups, Rs 475.54 with free delivery and Rs 474.54 in control. Margin before store cost was Rs 37.26 per night order with free delivery and Rs 61.99 in control, because the control group paid the Rs 25 delivery fee. So free delivery now gives away the fee without giving extra orders. Conversion barely moved, 21.53% against 21.18%, and margin per assigned user was worse with free delivery, Rs 27.82 against Rs 40.30. Repeat rate is already 85.72%, so the habit exists without a subsidy. Three orders are enough to test habit formation without paying for orders that would happen anyway, and the Rs 499 minimum basket protects order value, since night AOV is Rs 475.08. Stop blanket free delivery for everyone. Replace it with a small targeted test: free delivery only on a new night user's first 3 night orders within 14 days of their first night order, with a minimum basket of Rs 499, in one city at a time starting with Bengaluru. Measure margin per assigned user against a control group for 4 weeks. Continue only if margin per assigned user is not worse than control and repeat rate improves. Otherwise stop it fully.

### Risks and next checks

Night customers do come back. Of 8,968 customers who placed a night order, 7,687 placed 2 or more night orders. The repeat rate is 85.72%. Closing night delivery fully can lose these regular users. Night on-time performance was also better than day, at 80.31% for night orders and 66.58% for day orders.

There are two risks in my decision. First, reducing stores in Hyderabad and Gurugram can increase delivery distance and delivery time. We should track orders, on-time percentage and repeat rate every week after the change. If orders fall a lot, the saving will be smaller than my simple check.

Second, night refund rate was 2.72% of GMV, higher than the day refund rate of 1.81%. This needs a separate quality check. It does not change the store decision today but it can reduce trust if it keeps rising.

### Final line

Keep Bengaluru and Mumbai night delivery. Reduce night stores from 4 to 2 in Hyderabad, and from 4 to 2 in Gurugram. Stop blanket free delivery. Test it only on a new night user's first 3 night orders within 14 days, minimum basket Rs 499, starting in Bengaluru, and continue only if margin per assigned user is not worse than control and repeat rate improves. Review orders per store-night, margin per order, on-time percentage and repeat rate after 4 weeks, then decide the next step with fresh data.
