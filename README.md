# Hospital cost and quality pipeline

**Question:** which hospitals receive higher Medicare payments than their state peers
without better readmission results?

> **Finding (2024):** higher Medicare payments did not go with better readmission
> results. Across 2,788 hospitals the correlation was 0.002, effectively zero. 240 of
> them (9%) were paid at least 10% more than state peers and had more readmissions than
> expected, about what chance alone would give (251).

![Scatter chart of 1,803 hospitals. The dots form a flat cloud: higher payments do not go with fewer readmissions.](powerbi/cost-vs-quality.png)

The [Power BI report](powerbi/Hospital_Cost_vs_Quality.pbix) has four pages: an overview, cost
variation, cost vs. quality, and a detail page for each hospital. Download it and open it in the
free Power BI Desktop. It includes the 2024 data, so it needs no database.

`CMS data -> Python -> PostgreSQL (raw) -> dbt (staging, star schema) -> Power BI`

## Data
| Source | Covers | How it is loaded |
|---|---|---|
| [Medicare Inpatient Hospitals, by Provider and Service](https://data.cms.gov/provider-summary-by-type-of-service/medicare-inpatient-hospitals/medicare-inpatient-hospitals-by-provider-and-service) | Payments per hospital and procedure group (DRG), by year | API |
| [Hospital General Information](https://data.cms.gov/provider-data/dataset/xubh-q36u) | Location, ownership, star rating | Browser download |
| [Hospital Readmissions Reduction Program](https://data.cms.gov/provider-data/dataset/9n3s-kdb3) | Excess readmission ratios | Browser download |

## Setup (Windows)
Install Python 3.12 and PostgreSQL 17 or later (tested on 19), and create a database named `hospital`.
Keep the project in a short path such as `C:\projects\hospital-cost-quality`: Windows
limits full paths to 260 characters, and a deep folder breaks the install and dbt.
Then, in the project folder:

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Open `.env` and enter your PostgreSQL password.

## Run
Check the setup first with made-up data, which is kept in separate schemas:

```powershell
.\.venv\Scripts\python -m pytest
.\.venv\Scripts\python run_pipeline.py --sample
```

For real data, download the two CSV files linked above into `data/raw`, then run:

```powershell
.\.venv\Scripts\python run_pipeline.py --years 2024
```

Add more years with `--years 2022 2023 2024`. Rerunning replaces a year's rows, so it
never creates duplicates. Then refresh the report, or build it yourself with
[the Power BI guide](powerbi/dashboard_guide.md).

## Method
- **Cost index:** a hospital's payments divided by what other hospitals in its state
  were paid for the same mix of DRGs. DRGs with fewer than 3 peers are left out.
- **Quality:** the average excess readmission ratio. Above 1 means more readmissions
  than expected for similar patients.
- **Flag:** a cost index of at least 1.10 and an average ratio above 1. Both cut-offs
  are choices, so check how the results change when you move them.

## Limits
- **Medicare payments are not the hospital's own costs.** They are set by formula and
  include adjustments such as local wages, teaching and low-income patients. A high
  index is a reason to look closer, not proof of waste. Several of the highest scores
  belong to large public hospitals, such as Harris Health and Parkland in Texas.
- Hospitals with few discharges can have extreme scores, so filter them out of rankings.
- The data covers Original Medicare only, and leaves out hospital and DRG
  combinations with 10 or fewer discharges.
- Values such as "Too Few to Report" are treated as missing, never as zero.
- Costs cover calendar years, while readmissions cover a multi-year period.
- Results show associations, not causes.
