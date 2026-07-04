# Global Data Center Water & Electricity Usage Analysis

## Overview
This project analyzes water and electricity consumption trends across 693 country-year-facility-type records, covering 37 countries and 3 facility types (Enterprise/Standard, Colocation, Hyperscale/AI) from 2019-2025. The goal is to identify which countries and facility types drive the highest resource consumption, how usage has trended over time, and where efficiency varies most.

As AI and cloud infrastructure continue to expand, data center resource consumption has become a growing sustainability concern. This analysis explores that theme through a business-analyst lens: consumption ranking, year-over-year trend analysis, efficiency benchmarking, and outlier detection.

## Dataset
- **Source**: Adapted from ["Global Data Center & AI Water/Electricity Usage"](https://www.kaggle.com/datasets/ashyou09/global-data-center-and-ai-waterelectricity-usage) (Kaggle)
- **Note**: Facility locations are based on real, publicly known data center sites. Actual water/electricity consumption figures are modeled estimates, since operational data at this level of detail is not publicly disclosed by most companies. This is standard practice for this class of sustainability dataset.
- **Processing**: The original dataset (126,770 rows, facility-level daily granularity) was cleaned to remove malformed/address-like country entries, converted from daily facility-level metrics to annual totals, and aggregated to a `country + year + facility_type` grain.
- **Final schema**: `country`, `year`, `facility_type`, `water_usage_million_litres`, `electricity_usage_gwh`, `num_facilities`, `region`

## Tech Stack
- SQLite (portable, single-file database)
- Python (pandas) for data loading/cleaning
- SQL for all analysis (no external BI tool used)

## Business Questions & SQL Concepts Covered

| # | Concept | Business Question |
|---|---------|-------------------|
| 1 | GROUP BY + Aggregation | Which country/year/facility_type combinations consume the most water and electricity? |
| 2 | Window Function (RANK) | How do countries rank by total water usage? |
| 3 | Window Function (Running Total) | How has cumulative global electricity usage grown year over year? |
| 4 | CTE | What % of global water usage does each country represent? |
| 5 | LAG | What is the year-over-year % change in electricity usage per country? |
| 6 | LEAD | How does each year's water usage compare to the following year? |
| 7 | CASE WHEN | How do records classify into Low/Medium/High/Very High consumption tiers? |
| 8 | Correlated Subquery | Which facility type drives the most water usage within each country? |
| 9 | Subquery | Which countries exceed the global average water usage? |
| 10 | Ratio Calculation | What is the water usage per facility (an efficiency indicator)? |
| 11 | NTILE + PERCENT_RANK | How do countries benchmark against each other in electricity usage quartiles/percentiles? |

## Key Findings
- **The United States is an extreme outlier**, accounting for 70.9% of total global water usage (15.65M million litres) across all 37 countries in the dataset — more than 27x the next-highest country (Australia, 2.5%).
- **Global electricity usage grew steadily from 3.02M GWh in 2019 to 4.72M GWh in 2025** — a 56% increase over 7 years, with no single-year spikes, indicating consistent infrastructure expansion rather than volatile growth.
- **Hyperscale/AI facilities are the most water-intensive facility type by a wide margin.** Every one of the top 10 "water usage per facility" results belongs to a Hyperscale/AI site, led by New Zealand at ~5,669 million litres per facility — noticeably higher than Enterprise/Standard or Colocation facilities of similar scale.
- **After the U.S., consumption drops off sharply into a long tail**: Australia, the UK, and China each represent roughly 2-2.5% of global water usage, with the remaining 33 countries splitting the rest — a classic Pareto-style concentration pattern.

## How to Run
```bash
pip install pandas
python load_data.py        # loads CSV into project1.db
python run_queries.py      # runs all 11 queries, prints results
```

## Files
- `data/datacenter_water_usage.csv` — cleaned dataset
- `queries.sql` — all 11 SQL queries, documented
- `run_queries.py` — Python script to execute queries against the SQLite database
- `results/query_results.txt` — full output of all queries
