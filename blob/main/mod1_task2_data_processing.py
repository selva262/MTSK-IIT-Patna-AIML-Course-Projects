"""TrendPulse - Task-2: Clean the Task-1 created JSON and Save it as CSV."""

import glob
import sys

import pandas as pd


def load_data():
    """Load the newest trends_YYYYMMDD.json file from data/."""
    files = sorted(glob.glob("data/trends_*.json"))
    if not files:
        sys.exit("No JSON file found in data/. Run Task 1 first.")

    path = files[-1]  # dates in YYYYMMDD form sort oldest to newest
    df = pd.read_json(path)
    print(f"Loaded {len(df)} stories from {path}\n")
    return df


def clean_data(df):
    """Remove bad rows and fix data types."""
    df = df.drop_duplicates(subset="post_id")
    print(f"After removing duplicates: {len(df)}")

    df = df.dropna(subset=["post_id", "title", "score"]).copy()
    print(f"After removing nulls: {len(df)}")

    # Non-numeric scores become NaN and are dropped; missing comments mean 0
    df["score"] = pd.to_numeric(df["score"], errors="coerce")
    df = df.dropna(subset=["score"]).copy()
    df["score"] = df["score"].astype(int)
    df["num_comments"] = (
        pd.to_numeric(df["num_comments"], errors="coerce").fillna(0).astype(int)
    )

    df = df[df["score"] >= 5].copy()
    print(f"After removing low scores: {len(df)}")

    df["title"] = df["title"].str.strip()
    return df


def save_data(df):
    """Save the CSV and print a summary by category."""
    path = "data/trends_clean.csv"
    df.to_csv(path, index=False)
    print(f"\nSaved {len(df)} rows to {path}\n")

    print("Stories per category:")
    for category, count in df["category"].value_counts().items():
        print(f"  {category:<15} {count}")


if __name__ == "__main__":
    save_data(clean_data(load_data()))