"""Copy source data into Postgres unchanged, with every value stored as text.

Text keeps leading zeros in hospital ids, and leaves values such as
"Too Few to Report" for dbt to handle where the rule is visible.
"""
import csv
import io
import os
import re
from pathlib import Path

import psycopg2
import requests
from psycopg2 import sql
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from . import sample
from .sources import CSV_SOURCES, INPATIENT_API, INPATIENT_COLUMNS, INPATIENT_IDS

PAGE_SIZE = 5000


def clean_name(header: str) -> str:
    """'City/Town' -> 'citytown', 'Facility ID' -> 'facility_id'."""
    name = header.replace("\ufeff", "").strip().lower().replace("/", "")
    return re.sub(r"[^a-z0-9]+", "_", name).strip("_")


def pick_columns(rows, columns):
    """Return rows as lists in `columns` order. Fail if a column is missing."""
    picked = []
    for row in rows:
        cleaned = {clean_name(key): value for key, value in row.items() if key}
        missing = [column for column in columns if column not in cleaned]
        if missing:
            raise ValueError(f"Source is missing expected columns: {missing}")
        picked.append([cleaned[column] for column in columns])
    if not picked:
        raise ValueError("Source returned no rows")
    return picked


def connect():
    # Host, user, password and database come from the PG* variables in .env.
    return psycopg2.connect(connect_timeout=10)


def write_table(conn, table, columns, rows, year=None):
    """Replace a table's rows (or one year of them) in a single transaction.

    Rerunning gives the same result, and a failure leaves the old data in place.
    """
    schema = os.environ["RAW_SCHEMA"]
    target = sql.Identifier(schema, table)
    if year is not None:
        columns = ["year", *columns]
        rows = [[str(year), *row] for row in rows]

    buffer = io.StringIO()
    csv.writer(buffer).writerows(rows)
    buffer.seek(0)

    names = sql.SQL(", ").join(map(sql.Identifier, columns))
    definitions = sql.SQL(", ").join(
        sql.SQL("{} text").format(sql.Identifier(column)) for column in columns
    )
    with conn, conn.cursor() as cur:
        cur.execute(
            sql.SQL("create schema if not exists {}").format(sql.Identifier(schema))
        )
        cur.execute(
            sql.SQL(
                "create table if not exists {} "
                "({}, loaded_at timestamptz not null default now())"
            ).format(target, definitions)
        )
        if year is None:
            cur.execute(sql.SQL("delete from {}").format(target))
        else:
            cur.execute(
                sql.SQL("delete from {} where year = %s").format(target), [str(year)]
            )
        cur.copy_expert(
            sql.SQL("copy {} ({}) from stdin with (format csv)").format(target, names),
            buffer,
        )
    print(f"Loaded {len(rows):,} rows into {schema}.{table}")


def fetch_inpatient(year):
    if year not in INPATIENT_IDS:
        raise SystemExit(f"No dataset id for {year}. Known: {sorted(INPATIENT_IDS)}")
    url = INPATIENT_API.format(id=INPATIENT_IDS[year])

    session = requests.Session()
    retry = Retry(total=4, backoff_factor=1, status_forcelist=[429, 500, 502, 503])
    session.mount("https://", HTTPAdapter(max_retries=retry))

    def get(address, **params):
        response = session.get(address, params=params, timeout=60)
        response.raise_for_status()
        return response.json()

    expected = get(f"{url}/stats")["total_rows"]
    rows = []
    while len(rows) < expected:
        page = get(url, size=PAGE_SIZE, offset=len(rows))
        if not page:
            break
        rows.extend(page)
        print(f"  {year}: {len(rows):,} of {expected:,}")
    if len(rows) != expected:
        raise RuntimeError(f"{year}: expected {expected} rows but got {len(rows)}")
    return rows


def find_csv(folder: Path, name: str) -> Path:
    source = CSV_SOURCES[name]
    matches = sorted(folder.glob(source["pattern"]), key=lambda p: p.stat().st_mtime)
    if not matches:
        raise SystemExit(
            f"No file matching {source['pattern']} in {folder}.\n"
            f"Open {source['page']}, choose 'Download full dataset (CSV)', "
            "and save the file there."
        )
    return matches[-1]


def load_real(years, folder: Path):
    # Check for the manual downloads first, before the longer API load.
    files = {name: find_csv(folder, name) for name in CSV_SOURCES}
    conn = connect()
    try:
        for name, path in files.items():
            print(f"Reading {path.name}")
            with path.open(encoding="utf-8-sig", newline="") as handle:
                columns = CSV_SOURCES[name]["columns"]
                rows = pick_columns(csv.DictReader(handle), columns)
            write_table(conn, name, columns, rows)
        for year in years:
            rows = pick_columns(fetch_inpatient(year), INPATIENT_COLUMNS)
            write_table(conn, "inpatient", INPATIENT_COLUMNS, rows, year=year)
    finally:
        conn.close()


def load_sample():
    conn = connect()
    try:
        for name, rows in (
            ("hospital_info", sample.hospital_info()),
            ("readmissions", sample.readmissions()),
        ):
            columns = CSV_SOURCES[name]["columns"]
            write_table(conn, name, columns, pick_columns(rows, columns))
        rows = pick_columns(sample.inpatient(), INPATIENT_COLUMNS)
        write_table(conn, "inpatient", INPATIENT_COLUMNS, rows, year=sample.YEAR)
    finally:
        conn.close()
