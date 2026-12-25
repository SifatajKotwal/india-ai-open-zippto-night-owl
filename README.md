# Zippto Night Owl: Are Late-Night Orders Making or Losing Money?

India AI Open Round 2 project by Sifataj Kotwal (Data Analyst, Build level).

Zippto, a 10-minute grocery app, launched midnight-to-4 AM delivery in four cities on 28 September 2026 and waived the delivery fee for a random half of users. The CFO believes night orders burn cash. The growth team believes they build a habit. This project settles that decision with data.

## Main finding

Night orders lose Rs 21.52 per order overall, but the loss is not equal in every city. Bengaluru loses only Rs 1.77 per night order and is close to break-even. Hyderabad loses Rs 52.14 and Gurugram loses Rs 50.65, mainly because they do only about 23 orders per store-night against a break-even level of about 47. Free delivery lifted night orders by 14.85% over 8 weeks, but the lift fell from 36.57% in week 1 to about zero in week 8.

My decision: keep night delivery in Bengaluru and Mumbai, reduce night stores from 4 to 2 in Hyderabad and from 4 to 2 in Gurugram, and stop blanket free delivery. Test free delivery only on a new night user's first 3 night orders within 14 days, minimum basket Rs 499, starting in Bengaluru, and continue only if margin per assigned user is not worse than control and repeat rate improves.

## Links

- Live dashboard: https://india-ai-open-zip-ene9pahvp9jnzyvowkeajz.streamlit.app/
- Full report: `report/full-report.md` (PDF version: `report/zippto-night-owl-report.pdf`)
- CFO memo: `report/cfo-memo.md`

## Definitions

- Night: orders placed between 00:00 and 04:00 IST. Everything else is day.
- Since launch: orders placed on or after 28 September 2026, 00:00 IST.
- Analysis uses cleaned, delivered orders. Duplicates and test orders are removed, city spellings are standardised and timestamps are converted to IST.
- Refunds are separate negative rows linked by order_id. Each refund is counted with its original order, because the refund row time is exactly 6 hours after the original order.

## Repository structure

- `notebooks/01_data_cleaning_and_answers.ipynb` - data cleaning and the 12 business question answers
- `notebooks/02_bonus_halo_and_forecast.ipynb` - daytime halo test and 4-week night demand forecast with backtest
- `sql/12_business_questions.sql` - SQL queries for the 12 questions
- `dashboard/` - Streamlit dashboard code and grouped summary data
- `report/full-report.md` - full report with answer table, unit economics, experiment readout and CFO memo
- `report/zippto-night-owl-report.pdf` - PDF version of the full report
- `report/cfo-memo.md` - one-page CFO memo
- `docs/data-quality-log.md` - every data issue, rows affected and the fix
- `docs/ai-judgment-log.md` - where AI helped, how I checked it and one place it was wrong
- `docs/analysis-plan.md` - analysis plan

## How to run

Raw data is not committed to this repo. To run the notebooks, put the dataset CSV files in a `data` folder in the repo root, then run the notebooks from the `notebooks` folder.

To run the dashboard locally:

```bash
cd dashboard
pip install -r requirements.txt
streamlit run app.py
```

The dashboard reads grouped summary files in the `dashboard` folder, so it does not need the raw data.

## Bonus checks

- Daytime halo test and 4-week night demand forecast are in `notebooks/02_bonus_halo_and_forecast.ipynb`.
- The dashboard has an "Ask the data" section. It answers simple questions with rule-based calculations from the same summary table used by the dashboard. It does not use any external AI service or API key.

## Status

Analysis, dashboard, report and CFO memo are ready. The dashboard is live at the link above and the full report is linked above.
