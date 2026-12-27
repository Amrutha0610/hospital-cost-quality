"""Where the data comes from and which columns we keep.

Dataset ids were read from https://data.cms.gov/data.json on 2026-12-26.
When CMS publishes a new year, look up its id there and add it below.
"""

INPATIENT_API = "https://data.cms.gov/data-api/v1/dataset/{id}/data"

INPATIENT_IDS = {
    2019: "6f6d93e1-ecf8-4b93-9845-091faf20f274",
    2020: "ef5bdbe1-27b4-4296-b320-52bd5d2183d7",
    2021: "117d93f2-ce81-40fe-a4d4-8c03203b95e1",
    2022: "46bf50f8-0983-4ca2-b8d5-f2afbbf2e589",
    2023: "2f1e57ea-ac2f-4f62-aeb1-f8254307c395",
    2024: "ca9b5ef0-1386-4759-b2b6-5f9b35116786",
}

INPATIENT_COLUMNS = [
    "rndrng_prvdr_ccn",
    "rndrng_prvdr_org_name",
    "rndrng_prvdr_city",
    "rndrng_prvdr_state_abrvtn",
    "rndrng_prvdr_zip5",
    "drg_cd",
    "drg_desc",
    "tot_dschrgs",
    "avg_submtd_cvrd_chrg",
    "avg_tot_pymt_amt",
    "avg_mdcr_pymt_amt",
]

# These two are downloaded in a browser: CMS refused scripted requests to this
# part of its site when the project was set up. See the README.
CSV_SOURCES = {
    "hospital_info": {
        "pattern": "*Hospital_General_Information*.csv",
        "page": "https://data.cms.gov/provider-data/dataset/xubh-q36u",
        "columns": [
            "facility_id",
            "facility_name",
            "citytown",
            "state",
            "zip_code",
            "hospital_type",
            "hospital_ownership",
            "emergency_services",
            "hospital_overall_rating",
        ],
    },
    "readmissions": {
        "pattern": "*Readmissions_Reduction_Program*.csv",
        "page": "https://data.cms.gov/provider-data/dataset/9n3s-kdb3",
        "columns": [
            "facility_id",
            "facility_name",
            "state",
            "measure_name",
            "number_of_discharges",
            "excess_readmission_ratio",
            "predicted_readmission_rate",
            "expected_readmission_rate",
            "start_date",
            "end_date",
        ],
    },
}
