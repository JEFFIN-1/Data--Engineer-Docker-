import argparse
from pathlib import Path
import pandas as pd

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("day", nargs="?", default="0", help="day identifier")
    parser.add_argument("-o", "--output-dir", default=None, help="output directory (env OUTPUT_DIR used if not set)")
    args = parser.parse_args()

    out_dir = Path(args.output_dir or __import__("os").environ.get("OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)

    day = int(args.day)
    df = pd.DataFrame({"A": [1, 2], "B": [3, 4]})
    out_file = out_dir / f"output_day_{day}.parquet"

    df.to_parquet(out_file, engine="pyarrow")
    print("Wrote:", out_file)

if __name__ == "__main__":
    main()