import pytest

from ingest import sample
from ingest.load import clean_name, pick_columns
from ingest.sources import CSV_SOURCES, INPATIENT_COLUMNS


@pytest.mark.parametrize("header, expected", [
    ("Facility ID", "facility_id"),
    ("City/Town", "citytown"),
    ("\ufeffFacility Name", "facility_name"),
    ("Rndrng_Prvdr_CCN", "rndrng_prvdr_ccn"),
])
def test_clean_name(header, expected):
    assert clean_name(header) == expected


def test_leading_zeros_survive():
    assert pick_columns([{"Facility ID": "010001"}], ["facility_id"]) == [["010001"]]


def test_missing_column_is_an_error():
    with pytest.raises(ValueError, match="state"):
        pick_columns([{"Facility ID": "010001"}], ["facility_id", "state"])


def test_empty_source_is_an_error():
    with pytest.raises(ValueError, match="no rows"):
        pick_columns([], ["facility_id"])


def test_sample_has_every_expected_column():
    pick_columns(sample.inpatient(), INPATIENT_COLUMNS)
    pick_columns(sample.hospital_info(), CSV_SOURCES["hospital_info"]["columns"])
    pick_columns(sample.readmissions(), CSV_SOURCES["readmissions"]["columns"])
