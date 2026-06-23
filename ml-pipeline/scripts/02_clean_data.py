"""
02_clean_data.py
=================
Cleans the raw traffic_data export before feature engineering:
  - drops impossible/corrupt rows (negative or zero distance/duration)
  - enforces duration_in_traffic >= duration (traffic can only add time)
  - clips extreme outliers (sensor/API glitches) using IQR capping per mode
  - removes exact duplicates
  - parses timestamps

Input:  ml-pipeline/data/raw_traffic_data.csv
Output: ml-pipeline/data/cleaned_traffic_data.csv
"""
import pandas as pd
import numpy as np

IN_PATH = "/home/claude/commuteai/ml-pipeline/data/raw_traffic_data.csv"
OUT_PATH = "/home/claude/commuteai/ml-pipeline/data/cleaned_traffic_data.csv"


def clean(df: pd.DataFrame) -> pd.DataFrame:
    before = len(df)

    df["collected_at"] = pd.to_datetime(df["collected_at"])
    df = df.drop_duplicates()

    df = df[(df["distance_meters"] > 0) & (df["duration_seconds"] > 0) & (df["duration_in_traffic_seconds"] > 0)]

    # traffic duration can't be faster than free-flow duration
    df.loc[df["duration_in_traffic_seconds"] < df["duration_seconds"], "duration_in_traffic_seconds"] = df["duration_seconds"]

    # per-mode IQR capping on duration_in_traffic_seconds to remove glitches
    capped_frames = []
    for mode, g in df.groupby("transport_mode"):
        q1, q3 = g["duration_in_traffic_seconds"].quantile([0.01, 0.99])
        g = g[(g["duration_in_traffic_seconds"] >= q1) & (g["duration_in_traffic_seconds"] <= q3)]
        capped_frames.append(g)
    df = pd.concat(capped_frames, ignore_index=True)

    df = df.dropna(subset=["transport_mode", "distance_meters", "duration_in_traffic_seconds", "collected_at"])

    after = len(df)
    print(f"Cleaned {before:,} -> {after:,} rows ({before - after:,} removed, {(before-after)/before:.1%})")
    return df


if __name__ == "__main__":
    df = pd.read_csv(IN_PATH)
    df = clean(df)
    df.to_csv(OUT_PATH, index=False)
    print(f"Saved -> {OUT_PATH}")
