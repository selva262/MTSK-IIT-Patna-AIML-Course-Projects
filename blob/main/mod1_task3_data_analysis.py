"""TrendPulse - Task-3: Analyse the cleaned CSV(from Task-2) with Pandas and NumPy."""

import sys

import numpy as np
import pandas as pd

INPUT_PATH = "data/trends_clean.csv"
OUTPUT_PATH = "data/trends_analysed.csv"


def load_data():
    """Load the Task 2 output and show a first look at it."""
    try:
        df = pd.read_csv(INPUT_PATH)
    except FileNotFoundError:
        sys.exit(f"{INPUT_PATH} not found. Run Task 2 first.")
    if df.empty:
        sys.exit(f"{INPUT_PATH} has no rows to analyse.")

    print(f"Loaded data: {df.shape}\n")
    print("First 5 rows:")
    print(df.head().to_string(index=False))
    print(f"\nAverage score   : {df['score'].mean():,.2f}")
    print(f"Average comments: {df['num_comments'].mean():,.2f}")
    return df


def numpy_stats(df):
    """Answer the basic questions, using NumPy for the statistics."""
    scores = df["score"].to_numpy()

    print("\n--- NumPy Stats ---")
    print(f"Mean score   : {np.mean(scores):,.2f}")
    print(f"Median score : {np.median(scores):,.2f}")
    print(f"Std deviation: {np.std(scores):,.2f}")
    print(f"Max score    : {np.max(scores):,}")
    print(f"Min score    : {np.min(scores):,}")

    # np.unique gives each category with its count; argmax finds the biggest
    names, counts = np.unique(df["category"].to_numpy(dtype=str), return_counts=True)
    top = np.argmax(counts)
    print(f"\nMost stories in: {names[top]} ({counts[top]} stories)")

    story = df.iloc[np.argmax(df["num_comments"].to_numpy())]
    print(f'\nMost commented story: "{story["title"]}" '
          f"- {story['num_comments']:,} comments")


def add_columns(df):
    """Add discussion-per-upvote and an above-average flag."""
    # +1 avoids division by zero
    df["engagement"] = df["num_comments"] / (df["score"] + 1)
    df["is_popular"] = df["score"] > df["score"].mean()
    return df


def main():
    df = load_data()
    numpy_stats(df)
    df = add_columns(df)
    df.to_csv(OUTPUT_PATH, index=False)
    print(f"\nSaved to {OUTPUT_PATH}")


if __name__ == "__main__":
    main()