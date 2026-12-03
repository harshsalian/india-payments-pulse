"""
clean_data.py
-------------
Raw PhonePe Pulse CSVs  ->  clean CSVs that the dashboard (app.py) reads.

Usage
    python clean_data.py                       # reads ./raw_data, writes ./data
    python clean_data.py --raw my_raw --out data

What it fixes
    * drops the useless "Unnamed: 0" index column
    * renames "states" -> "state" and turns slugs into readable names
          andaman-&-nicobar-islands  ->  Andaman & Nicobar Islands
    * removes the trailing word " district" and title-cases district names
          north and middle andaman district -> North and Middle Andaman
      (so map_* and top_* files use the same district spelling)
    * trims whitespace, drops exact duplicate rows / rows with nulls
    * validates numbers (no negatives) and sorts rows
"""
import argparse
import re
from pathlib import Path

import pandas as pd

FILES = [
    "aggregated_transaction",
    "aggregated_user",
    "map_transaction",
    "map_user",
    "top_transaction",
    "top_user",
]
SMALL_WORDS = {"and", "of", "the"}


def _cap(word: str) -> str:
    """Upper-case only the first letter of a word (keeps '(bhadohi)' sane)."""
    return re.sub(r"[a-z]", lambda m: m.group().upper(), word, count=1)


def clean_state(s: str) -> str:
    s = s.strip().lower().replace("-&-", " & ").replace("-", " ")
    s = re.sub(r"\s+", " ", s)
    return " ".join(w if w == "&" else _cap(w) for w in s.split())


def clean_district(s: str) -> str:
    s = re.sub(r"\s+", " ", s.strip().lower())
    s = re.sub(r"\s+district$", "", s)
    words = s.split()
    out = [(_cap(w) if (i == 0 or w not in SMALL_WORDS) else w) for i, w in enumerate(words)]
    return " ".join(out)


def clean_file(name: str, raw_dir: Path, out_dir: Path) -> pd.DataFrame:
    df = pd.read_csv(raw_dir / f"{name}.csv")
    before = len(df)

    df = df.drop(columns=[c for c in df.columns if c.startswith("Unnamed")])
    df = df.rename(columns={"states": "state"})
    df["state"] = df["state"].astype(str).map(clean_state)
    if "district" in df.columns:
        df["district"] = df["district"].astype(str).map(clean_district)
    if "trans_type" in df.columns:
        df["trans_type"] = df["trans_type"].str.strip()
    if "brand" in df.columns:
        df["brand"] = df["brand"].str.strip().replace({"COOLPAD": "Coolpad"})

    df = df.dropna().drop_duplicates()
    df["year"] = df["year"].astype(int)
    df["quarter"] = df["quarter"].astype(int)

    num_cols = df.select_dtypes("number").columns.difference(["year", "quarter"])
    assert (df[num_cols] >= 0).all().all(), f"negative values in {name}"
    assert df["quarter"].between(1, 4).all(), f"bad quarter in {name}"

    sort_cols = [c for c in ["year", "quarter", "state", "district", "trans_type", "brand"] if c in df.columns]
    df = df.sort_values(sort_cols).reset_index(drop=True)

    out_dir.mkdir(parents=True, exist_ok=True)
    df.to_csv(out_dir / f"{name}.csv", index=False)
    print(f"{name:24s} rows {before:>6} -> {len(df):>6} | states {df['state'].nunique():>2} | "
          f"{df['year'].min()} Q{df[df['year']==df['year'].min()]['quarter'].min()} .. "
          f"{df['year'].max()} Q{df[df['year']==df['year'].max()]['quarter'].max()}")
    return df


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", default="raw_data", help="folder with the original CSVs")
    ap.add_argument("--out", default="data", help="folder for the cleaned CSVs")
    args = ap.parse_args()

    raw_dir, out_dir = Path(args.raw), Path(args.out)
    for name in FILES:
        clean_file(name, raw_dir, out_dir)
    print(f"\nDone. Clean files are in: {out_dir.resolve()}")


if __name__ == "__main__":
    main()
