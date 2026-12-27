"""Load the raw data, then build and test the dbt models.

    python run_pipeline.py --sample          small made-up dataset, no downloads
    python run_pipeline.py --years 2024      real CMS data
    python run_pipeline.py --dbt-only        rebuild models without reloading
"""
import argparse
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent


def run_dbt() -> None:
    from dbt.cli.main import dbtRunner

    dbt_dir = str(ROOT / "dbt")
    result = dbtRunner().invoke(
        ["build", "--project-dir", dbt_dir, "--profiles-dir", dbt_dir]
    )
    if not result.success:
        sys.exit("dbt build failed. See the messages above.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--years", nargs="+", type=int, default=[2024])
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--sample", action="store_true")
    mode.add_argument("--dbt-only", action="store_true")
    args = parser.parse_args()

    load_dotenv(ROOT / ".env")
    # Sample data gets its own schemas, so it can never mix with real data.
    os.environ["RAW_SCHEMA"] = "raw_sample" if args.sample else "raw"
    os.environ["DBT_SCHEMA"] = "analytics_sample" if args.sample else "analytics"

    from ingest import load, sample

    if args.sample:
        load.load_sample()
    elif not args.dbt_only:
        load.load_real(args.years, ROOT / "data" / "raw")

    run_dbt()

    if args.sample:
        sample.check_results()
    print("Pipeline finished.")


if __name__ == "__main__":
    main()
