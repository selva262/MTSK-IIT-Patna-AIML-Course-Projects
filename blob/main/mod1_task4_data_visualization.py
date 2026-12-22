"""TrendPulse - Task-4: Chart the analysed data(from Task-3) with Matplotlib."""

import os
import sys

import matplotlib.pyplot as plt
import pandas as pd

INPUT_PATH = "data/trends_analysed.csv"
OUTPUT_DIR = "outputs"


def shorten(title, limit=50):
    """Keep y-axis labels to at most `limit` characters."""
    return title if len(title) <= limit else title[: limit - 3] + "..."


# Each drawing function takes an axis, so the same code serves
# both the single charts and the dashboard.
def plot_top_stories(ax, df):
    top = df.nlargest(10, "score")
    positions = range(len(top))
    # Plot by position so two identical short titles don't merge into one bar
    ax.barh(positions, top["score"], color="steelblue")
    # Escape $ so Matplotlib doesn't read titles as maths
    labels = [shorten(t).replace("$", r"\$") for t in top["title"]]
    ax.set_yticks(positions, labels=labels)
    ax.invert_yaxis()  # highest score at the top
    ax.set_title("Top 10 Stories by Score")
    ax.set_xlabel("Score")
    ax.set_ylabel("Story")


def plot_categories(ax, df):
    counts = df["category"].value_counts()
    colours = plt.cm.tab10(range(len(counts)))  # one colour per bar
    ax.bar(counts.index, counts.values, color=colours)
    ax.set_title("Stories per Category")
    ax.set_xlabel("Category")
    ax.set_ylabel("Number of stories")
    ax.tick_params(axis="x", rotation=30)


def plot_scatter(ax, df):
    groups = [(True, "Popular", "tomato"), (False, "Not popular", "grey")]
    for flag, label, colour in groups:
        subset = df[df["is_popular"] == flag]
        ax.scatter(subset["score"], subset["num_comments"],
                   label=label, color=colour, alpha=0.7)
    ax.set_title("Score vs Comments")
    ax.set_xlabel("Score")
    ax.set_ylabel("Number of comments")
    ax.legend()


def save_chart(plot, df, filename, size):
    """Draw one chart on its own figure and save it."""
    fig, ax = plt.subplots(figsize=size)
    plot(ax, df)
    fig.tight_layout()
    fig.savefig(os.path.join(OUTPUT_DIR, filename), dpi=150)


def main():
    try:
        df = pd.read_csv(INPUT_PATH)
    except FileNotFoundError:
        sys.exit(f"{INPUT_PATH} not found. Run Task 3 first.")

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    save_chart(plot_top_stories, df, "chart1_top_stories.png", (12, 6))
    save_chart(plot_categories, df, "chart2_categories.png", (8, 5))
    save_chart(plot_scatter, df, "chart3_scatter.png", (8, 5))

    # Bonus: all three charts in one figure
    fig, axes = plt.subplots(1, 3, figsize=(24, 7))
    plot_top_stories(axes[0], df)
    plot_categories(axes[1], df)
    plot_scatter(axes[2], df)
    fig.suptitle("TrendPulse Dashboard", fontsize=18)
    fig.tight_layout()
    fig.savefig(os.path.join(OUTPUT_DIR, "dashboard.png"), dpi=150)

    print(f"Charts saved in {OUTPUT_DIR}/")
    plt.show()  # only after every savefig


if __name__ == "__main__":
    main()