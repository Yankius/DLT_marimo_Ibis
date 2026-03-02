from pathlib import Path

import duckdb

DB_PATH = Path(__file__).resolve().parent / "taxi_rides.duckdb"
DATASET_NAME = "taxi_pipeline_dataset"
TABLE_NAME = "trips"


def main() -> None:
    if not DB_PATH.exists():
        raise FileNotFoundError(
            f"DuckDB file does not exist yet: {DB_PATH}. Run taxi_pipeline.py first."
        )

    con = duckdb.connect(str(DB_PATH))

    tables = con.execute(
        """
        SELECT table_schema, table_name
        FROM information_schema.tables
        WHERE table_schema = ?
        ORDER BY table_name
        """,
        [DATASET_NAME],
    ).fetchall()
    print("Tables in schema:", tables)

    full_table = f"{DATASET_NAME}.{TABLE_NAME}"
    row_count = con.execute(f"SELECT COUNT(*) FROM {full_table}").fetchone()[0]
    print(f"Row count in {full_table}: {row_count}")

    sample = con.execute(f"SELECT * FROM {full_table} LIMIT 5").fetchall()
    print("First 5 rows:")
    for row in sample:
        print(row)

    con.close()


if __name__ == "__main__":
    main()
