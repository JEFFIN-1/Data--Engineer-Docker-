import argparse
import os
from typing import Literal

import pandas as pd
from astroquery.gaia import Gaia
from sqlalchemy import create_engine


def color_class(bp_rp: float | None) -> Literal["blue", "white", "yellow", "orange", "red", "unknown"]:
    if bp_rp is None or pd.isna(bp_rp):
        return "unknown"
    if bp_rp < 0.0:
        return "blue"
    if bp_rp < 0.5:
        return "white"
    if bp_rp < 1.0:
        return "yellow"
    if bp_rp < 1.5:
        return "orange"
    return "red"


def main() -> None:
    parser = argparse.ArgumentParser(description="Fetch Gaia stars and load into PostgreSQL.")
    parser.add_argument("--limit", type=int, default=5000, help="Number of rows to ingest")
    parser.add_argument("--table", default="star_catalog", help="Target table name")
    args = parser.parse_args()

    query = f"""
    SELECT TOP {args.limit}
        gs.source_id,
        gs.ra,
        gs.dec,
        gs.parallax,
        gs.phot_g_mean_mag,
        gs.bp_rp,
        ap.radius_gspphot,
        ap.lum_flame
    FROM gaiadr3.gaia_source AS gs
    JOIN gaiadr3.astrophysical_parameters AS ap
      ON gs.source_id = ap.source_id
    WHERE gs.parallax > 0
      AND ap.radius_gspphot IS NOT NULL
      AND ap.lum_flame IS NOT NULL
    """

    job = Gaia.launch_job(query)
    df = job.get_results().to_pandas()

    df = df.rename(
        columns={
            "radius_gspphot": "radius_solar",
            "lum_flame": "luminosity_solar",
            "bp_rp": "color_index_bp_rp",
        }
    )
    df["distance_pc"] = 1000.0 / df["parallax"]
    df["intensity_relative"] = 10 ** (-0.4 * df["phot_g_mean_mag"])
    df["color_class"] = df["color_index_bp_rp"].apply(color_class)

    keep_cols = [
        "source_id",
        "ra",
        "dec",
        "parallax",
        "distance_pc",
        "radius_solar",
        "luminosity_solar",
        "intensity_relative",
        "color_index_bp_rp",
        "color_class",
        "phot_g_mean_mag",
    ]
    df = df[keep_cols]

    db_url = os.getenv(
        "DATABASE_URL",
        "postgresql://postgres:postgres@localhost:5432/astronomy",
    )
    engine = create_engine(db_url)

    df.to_sql(
        args.table,
        engine,
        if_exists="append",
        index=False,
        method="multi",
        chunksize=1000,
    )
    print(f"Loaded {len(df)} stars into table '{args.table}'.")


if __name__ == "__main__":
    main()
