from pathlib import Path
import os

import dlt
import requests

BASE_URL = "https://us-central1-dlthub-analytics.cloudfunctions.net/data_engineering_zoomcamp_api"
DATASET_NAME = "taxi_pipeline_dataset"
DB_PATH = Path(__file__).resolve().parent / "taxi_rides.duckdb"
os.environ["DESTINATION__DUCKDB__CREDENTIALS"] = str(DB_PATH)


def get_trips():
    """Paginated generator that adds a stable primary key for each row."""
    page = 1
    ride_id = 1

    while True:
        resp = requests.get(BASE_URL, params={"page": page}, timeout=30)
        resp.raise_for_status()
        rows = resp.json()
        if not rows:
            break

        for row in rows:
            row["ride_id"] = ride_id
            ride_id += 1
            yield row

        page += 1


@dlt.source
def taxi_pipeline_source():
    yield dlt.resource(get_trips, name="trips", primary_key="ride_id")


pipeline = dlt.pipeline(
    pipeline_name="taxi_pipeline",
    destination="duckdb",
    dataset_name=DATASET_NAME,
    progress="log",
)


if __name__ == "__main__":
    load_info = pipeline.run(taxi_pipeline_source())
    print(load_info)
    print(f"DuckDB file: {DB_PATH}")
