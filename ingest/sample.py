"""Made-up data with a known answer, used to check the pipeline's arithmetic.

Every hospital charges the same base price except two:
  010001  costs 50% more and has worse readmissions  -> should be flagged
  100001  costs 50% more but has better readmissions -> should not be flagged
"""
import os

YEAR = 2024
HOSPITALS = [(f"{prefix}{n:04d}", state)
             for prefix, state in (("01", "AL"), ("10", "FL"))
             for n in range(1, 7)]
DRGS = {"003": 100000, "291": 10000, "470": 14000, "871": 13000}
EXPENSIVE = {"010001", "100001"}
EXPECTED_FLAGGED = {"010001"}


def inpatient():
    rows = []
    for i, (facility, state) in enumerate(HOSPITALS):
        for j, (drg, price) in enumerate(DRGS.items()):
            payment = price * (1.5 if facility in EXPENSIVE else 1.0)
            rows.append({
                "Rndrng_Prvdr_CCN": facility,
                "Rndrng_Prvdr_Org_Name": f"Sample Hospital {facility}",
                "Rndrng_Prvdr_City": "Sampletown",
                "Rndrng_Prvdr_State_Abrvtn": state,
                "Rndrng_Prvdr_Zip5": "00501",
                "DRG_Cd": drg,
                "DRG_Desc": f"SAMPLE PROCEDURE {drg}",
                "Tot_Dschrgs": str(11 + i + 5 * j),
                "Avg_Submtd_Cvrd_Chrg": str(payment * 4),
                "Avg_Tot_Pymt_Amt": str(payment),
                "Avg_Mdcr_Pymt_Amt": str(payment * 0.85),
            })
    return rows


def hospital_info():
    # The last hospital is left out on purpose: real files don't fully overlap.
    return [{
        "Facility ID": facility,
        "Facility Name": f"SAMPLE HOSPITAL {facility}",
        "City/Town": "SAMPLETOWN",
        "State": state,
        "ZIP Code": "00501",
        "Hospital Type": "Acute Care Hospitals",
        "Hospital Ownership": "Voluntary non-profit - Private",
        "Emergency Services": "Yes",
        "Hospital overall rating": "Not Available" if i == 3 else str(1 + i % 5),
    } for i, (facility, state) in enumerate(HOSPITALS[:-1])]


def readmissions():
    rows = []
    for i, (facility, state) in enumerate(HOSPITALS):
        ratio = {"010001": 1.10, "100001": 0.90}.get(facility, 1.0)
        for measure in ("READM-30-HF-HRRP", "READM-30-PN-HRRP"):
            missing = i == 4 and measure == "READM-30-PN-HRRP"
            rows.append({
                "Facility Name": f"SAMPLE HOSPITAL {facility}",
                "Facility ID": facility,
                "State": state,
                "Measure Name": measure,
                "Number of Discharges": "N/A" if missing else "200",
                "Excess Readmission Ratio": "N/A" if missing else f"{ratio:.4f}",
                "Predicted Readmission Rate": "N/A" if missing else f"{20 * ratio:.4f}",
                "Expected Readmission Rate": "N/A" if missing else "20.0000",
                "Start Date": "07/01/2021",
                "End Date": "06/30/2024",
            })
    return rows


def check_results():
    from .load import connect

    conn = connect()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "select facility_id, cost_index, is_high_cost_low_quality "
                f"from {os.environ['DBT_SCHEMA']}.mart_hospital_year"
            )
            rows = cur.fetchall()
    finally:
        conn.close()
    flagged = {facility for facility, _, flag in rows if flag}
    index = {facility: float(value) for facility, value, _ in rows}
    if len(rows) != len(HOSPITALS) or flagged != EXPECTED_FLAGGED:
        raise SystemExit(f"Sample check failed: {len(rows)} rows, flagged {flagged}")
    if any(abs(index[facility] - 1.5) > 0.0001 for facility in EXPENSIVE):
        raise SystemExit(f"Sample check failed: cost index {index}")
    print("Sample check passed: the cost index and flag match the known answer.")
