# Airline Loyalty Program Analytics

An end-to-end analytics project on the loyalty program of **Northern Lights Air (NLA)**, a fictitious Canadian airline. The project covers a reproducible Python/SQLite data pipeline, exploratory analysis, statistical testing, and a Power BI dashboard, and answers five business questions about customer value, churn, flight activity, and a 2018 enrollment promotion.

> **Portfolio project** by Rohan Mishra  · [LinkedIn](https://www.linkedin.com/in/rohan-mishra-6391bb372/) · [GitHub](https://github.com/RohanMishra47)

---

## Business Context

To improve program enrollment, NLA ran a promotion between **February and April 2018**. The dataset covers loyalty program signups, enrollment and cancellation details, customer demographics, and monthly flight activity. This project investigates what drives customer value and retention, and whether the promotion brought in better customers.

### Business questions

1. What drives Customer Lifetime Value (CLV): enrollment type, loyalty tier, education, province, or marital status?
2. Which customers are churn risks, and what distinguishes cancelled from active members?
3. How does flight activity (flights, distance, points) trend across 2017-2018, seasonally and by segment?
4. Is the "2018 Promotion" enrollment channel acquiring better customers than "Standard"?
5. Which provinces/cities are under- or over-indexed on revenue potential relative to member count?

---

## Key Findings

| # | Finding |
|---|---------|
| 1 | **Loyalty tier is the only meaningful driver of CLV.** Average CLV is 10.7k for Aurora, 8.0k for Nova, and 6.7k for Star. Education, province, marital status, and enrollment type show only modest differences. |
| 2 | **Churn is a first-year problem.** 31.2% of members churn within their first 12 months, versus 2.1% for members with more than 48 months of tenure. |
| 3 | **Engagement separates churned from active members; value does not.** Active members averaged 33.3 flights versus 10.1 for churned members, while average CLV was nearly the same (7,969 vs 8,132). |
| 4 | **Demand is strongly seasonal and grew 27.9% in 2018** (285.5K flights vs 223.3K). Summer peaks, December is a secondary peak, and growth stepped up sharply from May 2018. |
| 5 | **The 2018 Promotion cohort matches Standard on CLV and churn but is far more engaged** (4.2 vs 1.2 flights per active month). This is an association; the data cannot prove the promotion caused it. |
| 6 | **Churned value is concentrated.** Ontario, British Columbia, and Quebec hold about 78% of the total CLV of churned members. |

Full detail, supporting charts, caveats, and recommendations are in **[docs/findings.md](docs/findings.md)**.

<!-- Optionally embed 2-3 charts here, for example:
![Churn by tenure](plots/eda/churn_by_tenure.png)
![Quarterly flights](plots/eda/quarterly_flight_trends.png)
-->

---

## Power BI Dashboard

<!-- VERIFY: confirm page names, slicers, and measures match the final .pbix, then add screenshots. -->

The dashboard (`powerbi/airline_loyalty_dashboard.pbix`) is built on a star schema: `Fact_FlightActivity` (customer-month grain), `Dim_Customer`, and `Dim_Calendar` (marked as the date table). Pages map to the five business questions:

1. Executive Overview
2. Customer Segmentation and CLV
3. Churn Analysis
4. Flight Activity Trends
5. Enrollment Channel Comparison

Slicers: Year, Province, Loyalty Card, Enrollment Type.

<!-- Add screenshots, for example:
![Executive Overview](docs/images/dashboard_executive_overview.png)
-->

---

## Dataset

Source: [Maven Analytics Playground](https://mavenanalytics.io/data-playground/airline-loyalty-program) (Airline Loyalty Program). All data is fictitious.

| File | Description | Rows (raw) |
|------|-------------|-----------:|
| `Customer Loyalty History.csv` | One row per member: location, demographics, salary, loyalty card, CLV, enrollment and cancellation dates | 16,737 |
| `Customer Flight Activity.csv` | Monthly flights, distance, and points per member (2017-2018) | 392,936 |
| `Calendar.csv` | Daily calendar table (2012-2018) | 2,557 |
| `Airline Loyalty Data Dictionary.csv` | Field descriptions | 24 |

**Note on CLV:** per the data dictionary, CLV is the *total invoice value of all flights ever booked by the member*. It is a historical measure of spend, not a forecast of future value.

The raw data is **not included** in this repository. Download it from Maven Analytics and place it in `data/raw/` (see below).

---

## Tech Stack

| Purpose | Tool |
|---------|------|
| Pipeline and analysis | Python (pandas) |
| Database and SQL | SQLite |
| Statistical tests | SciPy (Kruskal-Wallis, Mann-Whitney U) |
| Exploratory plots | matplotlib, seaborn |
| Dashboard | Power BI |
| Development | VS Code |

---

## Architecture

```
Raw CSVs  ->  SQLite (raw tables)  ->  Clean + Validate  ->  SQLite (clean tables)
                                                                  |
                                   +------------------------------+----------------+
                                   |                                               |
                          Export star schema (CSV)                         EDA plots (PNG)
                                   |
                              Power BI dashboard
```

`main.py` runs the full pipeline:

1. **Ingest** raw CSVs into SQLite
2. **Clean** the data
3. **Validate** the cleaned tables (row counts, key integrity, expected values)
4. **Save** validated tables to SQLite (`clean_loyalty_history`, `clean_flight_activity`)
5. **Export** Power BI tables to `data/processed/`
6. **Generate** EDA plots to `plots/eda/`

---

## Data Cleaning Highlights

Every decision, with its rationale, is documented in [docs/cleaning_log.md](docs/cleaning_log.md).

| Issue | Decision |
|-------|----------|
| 1,922 exact duplicate rows in flight activity | Removed (392,936 to 391,014 rows) |
| Missing salaries <!-- VERIFY: ~4,238 rows (~25%) --> and negative salaries <!-- VERIFY: 20 rows --> | Original values kept; flagged with `salary_is_missing` and `salary_is_suspicious` rather than imputed or altered |
| 1,735 postal codes failing the Canadian `A1A 1A1` format | Set to `NULL` in the clean table; flagged with `postal_code_is_valid`; raw values preserved |
| Enrollment/cancellation stored as separate year and month fields | Combined into proper dates (first of month) |
| No churn field in the source | `Is_Churned` derived from presence of a cancellation date |
| No end date for active members | `Tenure Months` measured to the last observed activity month (churned: to cancellation) |
| Flight activity recorded by year and month only | `Flight Date` created (first of month) |
| Categorical columns | Validated against expected value sets and cast to `category` |

---

## Repository Structure

```
airline-loyalty-analytics/
|-- data/                    # Local only (not tracked)
|   |-- raw/                 # Download from Maven Analytics
|   |-- processed/           # dim_calendar, dim_customer, fact_flight_activity (generated)
|   `-- loyalty.db           # SQLite database (generated)
|-- docs/
|   |-- cleaning_log.md      # Every cleaning decision and rationale
|   |-- findings.md          # Full analysis write-up
|   `-- project_structure.txt
|-- plots/eda/               # Generated analysis plots
|-- powerbi/
|   `-- airline_loyalty_dashboard.pbix
|-- sql/
|   |-- analysis/
|   `-- views/
|-- src/
|   |-- clean.py             # Cleaning and derived columns
|   |-- db.py                # Database connection helpers
|   |-- eda.py               # EDA plots
|   |-- export.py            # Power BI exports
|   |-- ingest.py            # CSV to SQLite
|   |-- investigate.py
|   `-- validate.py          # Data quality checks
|-- main.py                  # Runs the full pipeline
`-- README.md
```

<!-- VERIFY: update this tree if you add src/stats_tests.py, requirements.txt, or specific .sql files. -->

---

## How to Reproduce

**1. Clone and install dependencies**

```bash
git clone https://github.com/RohanMishra47/airline-loyalty-analytics.git
cd airline-loyalty-analytics
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

<!-- VERIFY: Python version used (for example, Python 3.11+). -->

**2. Add the raw data**

Download the four CSV files from [Maven Analytics](https://mavenanalytics.io/data-playground/airline-loyalty-program) and place them in `data/raw/`:

```
data/raw/
|-- Airline Loyalty Data Dictionary.csv
|-- Calendar.csv
|-- Customer Flight Activity.csv
`-- Customer Loyalty History.csv
```

**3. Run the pipeline**

```bash
python main.py
```

This builds `data/loyalty.db`, writes the Power BI tables to `data/processed/`, and saves the plots to `plots/eda/`.

**4. (Optional) Reproduce the statistical tests**

```bash
python -m src.stats_tests
```

<!-- VERIFY: only keep step 4 if you save the script as src/stats_tests.py. -->

**5. Open the dashboard**

Open `powerbi/airline_loyalty_dashboard.pbix` in Power BI Desktop. If the data source path breaks, point it to the files in `data/processed/`.

---

## Limitations

- **Two years of flight history** (2017-2018) limits seasonality and long-term retention conclusions.
- **CLV is historical invoice value**, not predicted future value, and it shows almost no correlation with activity or churn in this dataset. Dollar-impact figures should be read as exposure, not forecast revenue.
- **The promotion cohort was only observed in 2018**, so engagement and churn comparisons with Standard members are not tenure-adjusted.
- **Findings are associations**, not causal estimates.
- **City-level analysis was not completed**; geographic findings are at province level.
- **Small provinces** (Yukon, Prince Edward Island) have too few customers for reliable rates.

See [docs/findings.md](docs/findings.md#limitations-and-next-steps) for next steps.

---

## Author and License

**Rohan Mishra** · [LinkedIn](https://www.linkedin.com/in/rohan-mishra-6391bb372/) · [GitHub](https://github.com/RohanMishra47) · [Portfolio](https://rohan-mishra.vercel.app/)

License: [MIT](LICENSE)
