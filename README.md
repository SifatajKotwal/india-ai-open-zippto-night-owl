# Zippto Night Owl: Are Late-Night Orders Making or Losing Money?

India AI Open Round 2 project by Sifataj Kotwal (Data Analyst, Build level).

Zippto, a 10-minute grocery app, launched midnight-to-4 AM delivery in four cities and waived the delivery fee for a random half of users. The CFO believes night orders burn cash. The growth team believes they build a habit. This project settles that decision with data.

## What this project will answer

1. Are night orders contribution-margin positive after rider, packaging and night store costs?
2. Which city and hour band drive the result?
3. Did free night delivery change ordering behaviour, and can that result be trusted?
4. Should Zippto continue, change or stop night delivery?

## Definitions

- Night: orders placed between 00:00 and 04:00 IST. Everything else is day.
- Since launch: orders placed on or after 28 September 2026, 00:00 IST.
- Analysis uses cleaned, delivered orders. Duplicates and test orders are removed, city spellings are standardised and timestamps are converted to IST.
- Refunds are separate negative rows linked by order_id.

## Repository structure

- `sql/` - reproducible queries for the 12 business questions
- `notebooks/` - data-quality checks, unit economics and experiment analysis
- `dashboard/` - live dashboard build and metric definitions
- `report/` - CFO memo, answer table and AI judgment log
- `docs/` - definitions, cleaning decisions and analysis plan

## Status

Work in progress during the Round 2 build window. Results, dashboard link and report link will be added here before submission.
