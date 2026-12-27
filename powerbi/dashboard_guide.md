# Power BI dashboard: step by step

Menu names can differ slightly between Power BI versions. Save often with **Ctrl+S**.

## Step 1: Load the data
1. Open Power BI Desktop and start a **Blank report**.
2. **Home > Get data > More**, search for **PostgreSQL database**, then **Connect**.
3. Server: `localhost`. Database: `hospital`. Mode: **Import**. Select **OK**.
4. At the sign-in window choose **Database** on the left. User: `postgres`. Enter your
   PostgreSQL password, then **Connect**. Accept the unencrypted connection warning if it
   appears: the database is on your own PC.
5. Tick these six tables. Their names start with `analytics.`, not `analytics_sample.`:
   `dim_hospital`, `dim_drg`, `dim_year`, `fact_inpatient_cost`, `fact_readmission`,
   `mart_hospital_year`.
6. Select **Load**.
7. If the tables appear as `analytics dim_hospital` and so on, right-click each one,
   choose **Rename**, and remove `analytics `. The formulas below need the short names.

## Step 2: Set up the relationships
1. Open **Model view** (left edge).
2. **Home > Manage relationships**. Delete any that aren't in this table.
3. Add the missing ones with **New relationship**. For each, set cardinality to
   **One to many** from the first table to the second, and cross-filter to **Single**.

| From (one) | To (many) | Column |
|---|---|---|
| dim_hospital | fact_inpatient_cost | facility_id |
| dim_hospital | fact_readmission | facility_id |
| dim_hospital | mart_hospital_year | facility_id |
| dim_drg | fact_inpatient_cost | drg_code |
| dim_year | fact_inpatient_cost | year |
| dim_year | mart_hospital_year | year |

## Step 3: Prepare the columns
1. Open **Table view** and select `dim_hospital`.
2. **Table tools > New column**, then paste this. Many hospitals share a name, so the ID
   keeps them apart:

```dax
Hospital = dim_hospital[facility_name] & " (" & dim_hospital[facility_id] & ")"
```

3. Select the `state` column. In **Column tools**, set **Data category** to
   **State or Province**.
4. Select `dim_year[year]` and set **Summarization** to **Don't summarize**. Do the same
   for `dim_hospital[overall_rating]`.

## Step 4: Create the measures
Select `fact_inpatient_cost`, choose **New measure**, paste one formula and press Enter.
Repeat for each. Set the format in **Measure tools**.

| Measure | Format |
|---|---|
| Total Payments, Payment per Discharge, Payment Above Peers | Currency, 0 decimals |
| Total Discharges, Flagged Hospitals | Whole number with thousands separator |
| Cost Index | Decimal, 2 places |
| Excess Readmission Ratio | Decimal, 3 places |

```dax
Total Payments = SUM ( fact_inpatient_cost[total_payment] )
```
```dax
Total Discharges = SUM ( fact_inpatient_cost[discharges] )
```
```dax
Payment per Discharge = DIVIDE ( [Total Payments], [Total Discharges] )
```
```dax
Cost Index =
DIVIDE (
    SUM ( mart_hospital_year[comparable_payment] ),
    SUM ( mart_hospital_year[expected_payment] )
)
```
```dax
Payment Above Peers =
SUM ( mart_hospital_year[comparable_payment] )
    - SUM ( mart_hospital_year[expected_payment] )
```
```dax
Excess Readmission Ratio = AVERAGE ( fact_readmission[excess_readmission_ratio] )
```
```dax
Flagged Hospitals =
CALCULATE (
    DISTINCTCOUNT ( mart_hospital_year[facility_id] ),
    mart_hospital_year[is_high_cost_low_quality] = TRUE ()
)
```

## Step 5: Page 1, Overview
1. In **Report view**, rename the page to `Overview`.
2. Add four **Card** visuals: Total Payments, Total Discharges, Payment per Discharge and
   Flagged Hospitals.
3. **Stop and check.** With no filters they should show about $90.9 billion, 4,952,481,
   about $18,360, and 240. If not, go back to Step 2.
4. Add a **Clustered bar chart**. Y-axis: `dim_drg[drg_label]`. X-axis: Total Payments.
   In **Filters**, set `drg_label` to **Top N**, **Top 10**, by Total Payments.
5. Add a **Slicer** with `dim_hospital[state]`, style **Dropdown**.
6. Add a text box title: `Medicare inpatient payments, 2024`.

## Step 6: Page 2, Cost variation
1. Add a page named `Cost variation`.
2. Add a **Clustered bar chart**. Y-axis: `dim_hospital[state]`. X-axis: Payment per
   Discharge. Sort descending. A filled map also works, if maps are enabled in your version.
3. Add a second bar chart. Y-axis: `dim_hospital[Hospital]`. X-axis: Cost Index.
   Sort descending.
4. On that chart, drag Total Discharges into **Filters on this visual**, set **is greater than
   or equal to** `500`, and select **Apply filter**. Without this, tiny hospitals top it.
5. In **Format > X-axis**, leave the start at 0. In the **Analytics** pane, add a
   **Constant line** at `1` and label it `State peers`.
6. Add slicers for `dim_hospital[state]` and `dim_hospital[ownership]`.

## Step 7: Page 3, Cost vs. quality (your main finding)
1. Add a page named `Cost vs quality`.
2. Add a **Scatter chart**:
   - Values: `dim_hospital[Hospital]`
   - X-axis: Cost Index
   - Y-axis: Excess Readmission Ratio
   - Size: leave empty, so the dots stay small and overlap less
3. In **Filters on this visual**, set Total Discharges to at least `500`.
4. In **Format**, set the X-axis range to `0.5` to `2` so a few extreme hospitals don't
   squash the rest. Say so in a small note on the page.
5. In the **Analytics** pane, add an X constant line at `1.1`, a Y constant line at `1`,
   and a **Trend line** if your
   version offers it. It should be close to flat.
6. Title it with the finding: `Higher payments did not go with fewer readmissions`.
7. Add a text box: `Medicare payments include adjustments for local wages, teaching and
   low-income patients. A high index is a reason to look closer, not proof of waste.`

## Step 8: Page 4, Hospital detail
1. Add a page named `Hospital detail`.
2. With nothing selected, drag `dim_hospital[Hospital]` into **Add drill-through fields
   here** in the Visualizations pane. Power BI adds a back button.
3. Add **Cards** for `Hospital`, `ownership`, `overall_rating` (set to **First**, or
   **Minimum** if First isn't offered), Cost Index, Payment Above Peers and Total Discharges.
4. Add a bar chart. Y-axis: `dim_drg[drg_label]`. X-axis: Total Payments. Top 10.
5. Add a bar chart. Y-axis: `fact_readmission[condition]`. X-axis: Excess Readmission
   Ratio. Add a constant line at `1`.
6. Test it: on page 3, right-click a dot and choose **Drill through > Hospital detail**.

## Step 9: Polish
1. **View > Themes**: pick one simple theme and keep it for every page.
2. Use one strong color for what matters and gray for the rest.
3. Give each chart a title that says what it shows, not just the field names.
4. Add this footer to every page: `Source: CMS. Payments: 2024. Readmissions: July 2021
   to June 2024. Original Medicare only.`
5. On page 1, use **View > Sync slicers** to share the state slicer with page 2.

## Step 10: Save and share
1. Save as `Hospital_Cost_vs_Quality.pbix` in the `powerbi` folder.
2. **File > Export > Export to PDF**, and take a screenshot of page 3 for the README.
3. Record a one-minute screen video. Many reviewers won't open a .pbix file.

## Good to know
- The year slicer doesn't filter readmissions, which cover one multi-year period.
- A procedure slicer doesn't change the Cost Index, which covers all procedures.
- After loading more years, select **Home > Refresh** and add a line chart of
  Total Payments by `dim_year[year]` to page 1.
