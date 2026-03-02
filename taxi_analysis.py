import marimo

__generated_with = "0.20.2"
app = marimo.App(width="medium")


@app.cell
def _():
    from pathlib import Path

    import ibis
    import marimo as mo

    db_path = Path(__file__).resolve().parent / "taxi_rides.duckdb"
    con = ibis.duckdb.connect(str(db_path))
    trips = con.table("trips", database="taxi_pipeline_dataset")

    mo.md(f"## Taxi analysis\nUsing DuckDB file: `{db_path}`")
    return ibis, trips


@app.cell
def _(trips):
    # Useful for building your own cells with correct names
    trips.schema()
    return


@app.cell
def _(trips):
    row_count_expr = trips.count().name("row_count")
    row_count = row_count_expr.execute()
    row_count
    return


@app.cell
def _(trips):
    sample = trips.limit(10).execute()
    sample
    return


@app.cell
def _(trips):
    fare_stats = trips.aggregate(
        min_fare=trips.fare_amt.min(),
        avg_fare=trips.fare_amt.mean(),
        max_fare=trips.fare_amt.max(),
        avg_tip=trips.tip_amt.mean(),
    ).execute()
    fare_stats
    return


@app.cell
def _(ibis, trips):
    payment_breakdown = (
        trips.group_by("payment_type")
        .aggregate(
            rides=trips.count(),
            avg_fare=trips.fare_amt.mean(),
            avg_tip=trips.tip_amt.mean(),
        )
        .order_by(ibis.desc("rides"))
        .execute()
    )
    payment_breakdown
    return


@app.cell
def _(ibis, trips):
    top_pickups = (
        trips.group_by("start_lon", "start_lat")
        .aggregate(rides=trips.count())
        .order_by(ibis.desc("rides"))
        .limit(10)
        .execute()
    )
    top_pickups
    return


@app.cell
def _(trips):
    # Start and end date of the dataset (based on pickup and dropoff timestamps)
    date_range = trips.aggregate(
        pickup_start=trips.trip_pickup_date_time.min(),
        pickup_end=trips.trip_pickup_date_time.max(),
        dropoff_start=trips.trip_dropoff_date_time.min(),
        dropoff_end=trips.trip_dropoff_date_time.max(),
    ).execute()

    date_range

    return


@app.cell
def _(trips):
    # Proportion of trips paid with credit card
    (
        trips.aggregate(
            credit_proportion=(trips.payment_type == "Credit").cast("int64").mean()
        ).execute()
    )

    return


@app.cell
def _(trips):
    tips_total = trips.aggregate(
        total_tips=trips.tip_amt.fill_null(0).sum()
    ).execute()

    tips_total

    return


if __name__ == "__main__":
    app.run()
