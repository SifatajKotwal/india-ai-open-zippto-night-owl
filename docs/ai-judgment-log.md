# AI judgment log

AI tools were allowed in this challenge, so I used AI as an assistant. This log says where it helped, how I checked the work and one place where it was wrong. The business decisions in the report are mine: a city-wise decision, reducing night stores from 4 to 2 in Hyderabad and from 4 to 2 in Gurugram, and stopping blanket free delivery in favour of a small targeted test for new night users.

## Where AI helped

- **Understanding the problem.** I discussed the brief with AI first and broke it into small parts: clean the data, answer the 12 questions, calculate margin, read the experiment, build a dashboard and write the memo. This helped me plan the work during my exams.
- **Code structure.** AI suggested the structure for the Python cleaning notebook and the SQL file, and helped me debug when code did not run. I reviewed the logic, tested it on the data and changed it where the output did not match my checks.
- **Dashboard structure.** AI helped me plan the Streamlit dashboard layout, the filters and the scenario checker for changing the number of night stores.
- **Report wording.** AI helped me improve the wording of the report and CFO memo. The decision and the numbers came from my analysis. I kept the language simple so I can explain every line myself.
- **Checking my thinking.** I used AI like a strict judge. It questioned weak points, for example whether the experiment lift was really habit formation or only a novelty effect. That pushed me to check the weekly lift instead of only the overall lift.

## How I checked the work

- **Row counts at every step.** Raw data had 340,249 rows. After removing 3,702 duplicates and 900 remaining test rows, 335,647 rows were left. Delivered, refund and cancelled counts add up to that number. If a cleaning step changed the count in a way I could not explain, I stopped and checked it.
- **Notebook and SQL match.** Every answer in the report comes out of both the notebook and the SQL file. I ran the SQL file separately and compared all 12 answers with the notebook numbers.
- **Margin checked by hand.** I calculated the night margin build-up myself: net revenue Rs 113.71, minus rider Rs 58, minus packaging Rs 7, minus store cost Rs 70.23, gives Rs -21.52 per order. Store cost is 16 stores times 56 nights times Rs 2,300, divided by 29,343 night orders.
- **Experiment denominator checked.** I made sure all assigned users stay in the denominator, including users who never ordered at night. Dropping them would make the lift look bigger than it is.
- **Dashboard numbers reconciled.** The dashboard reads grouped totals from the cleaned data. I checked that the headline numbers with all filters selected match the report numbers.
- **Ask the data checked.** The dashboard "Ask the data" section is rule-based and uses only the dashboard summary table, with no external AI service. I tested its answers against the report numbers, including night margin Rs -21.52, Hyderabad Rs -52.14, free delivery lift 14.85% and repeat rate 85.72%. If a question is not understood, it says so instead of guessing.
- **Definitions kept fixed.** Night is 00:00 to 04:00 IST and since launch is 28 September 2026 or later, in the notebook, SQL, dashboard and report. I did not let the definition change between files.

## One place AI was wrong

At the start, the first exploration assumed refund rows share the same order_id as the original order, and that duplicate order_ids might include refund rows. That was wrong.

When I checked the data, refund order_ids end with -R, for example the refund for order O123 is O123-R. Duplicate order_ids were copies of the same order with the same status, not refunds. The bigger trap was the refund time. Every refund row was recorded exactly 6 hours after the original order. If refunds are grouped by their own row time, night refunds look like morning day refunds and the refund rate comes out wrong: night 3.71% and day 1.66%, instead of the correct night 2.72% and day 1.81%.

I caught this by joining each refund to its original order and comparing the times. After that I fixed the rule: every refund is counted with its original order city, night or day group and launch date, in the notebook, SQL and report.

The lesson I took from this is simple. AI can suggest a structure quickly, but the data decides whether the structure is right. I checked the order ids and times myself before trusting the refund numbers.

## What I would do next time

I would write the data checks first, before any analysis code: duplicate keys, time zones, refund linkage and row count reconciliation. In this project those checks caught the biggest errors. I would also test the dashboard link in an incognito window earlier, instead of near the submission date.
