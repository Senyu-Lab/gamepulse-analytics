
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATABASE_PATH = PROJECT_ROOT / "data" / "gamepulse.duckdb"
SQL_PATH = (
    PROJECT_ROOT
    / "src"
    / "analysis"
    / "ccu_activity_change_analysis.sql"
)
OUTPUT_DIR = PROJECT_ROOT / "docs" / "images"


def load_data():
    with duckdb.connect(str(DATABASE_PATH), read_only=True) as conn:
        sql = SQL_PATH.read_text(encoding="utf-8")
        return conn.execute(sql).fetchdf()


def plot_activity_group(df) -> None:
    group_order = ["Growth", "Stable", "Decline"]

    counts = (
        df["activity_group"]
        .value_counts()
        .reindex(group_order, fill_value=0)
    )

    colors = {
        "Growth": "steelblue",
        "Stable": "gray",
        "Decline": "indianred",
    }

    fig, ax = plt.subplots(figsize=(9, 6))

    bars = ax.bar(
        counts.index,
        counts.values,
        color=[colors[group] for group in counts.index],
    )

    ax.set_title("Game Activity Change Classification")
    ax.set_xlabel("Activity Group")
    ax.set_ylabel("Number of Games")

    for bar, value in zip(bars, counts.values):
        percentage = value / len(df) * 100

        ax.annotate(
            f"{value} ({percentage:.1f}%)",
            xy=(bar.get_x() + bar.get_width() / 2, bar.get_height()),
            xytext=(0, 5),
            textcoords="offset points",
            ha="center",
        )

    ax.grid(axis="y", linestyle="--", alpha=0.3)
    ax.set_axisbelow(True)

    fig.tight_layout()
    fig.savefig(OUTPUT_DIR / "activity-change-group.png", dpi=150)
    plt.close(fig)


def plot_absolute_growth(df) -> None:
    top_games = (
        df.nlargest(10, "absolute_change")
        .sort_values("absolute_change")
    )

    fig, ax = plt.subplots(figsize=(12, 7))

    bars = ax.barh(
        top_games["name"],
        top_games["absolute_change"],
        color="steelblue",
    )

    ax.set_title("Top 10 Games by Absolute CCU Growth")
    ax.set_xlabel("Change in Average Daily Peak CCU")
    ax.set_ylabel("Game")
    ax.ticklabel_format(axis="x", style="plain")

    for bar, value in zip(bars, top_games["absolute_change"]):
        ax.annotate(
            f"+{value:,.0f}",
            xy=(bar.get_width(), bar.get_y() + bar.get_height() / 2),
            xytext=(5, 0),
            textcoords="offset points",
            va="center",
            fontsize=9,
        )

    ax.grid(axis="x", linestyle="--", alpha=0.3)
    ax.set_axisbelow(True)

    fig.tight_layout()
    fig.savefig(OUTPUT_DIR / "activity-change-growth.png", dpi=150)
    plt.close(fig)


def plot_absolute_decline(df) -> None:
    top_games = (
        df.nsmallest(10, "absolute_change")
        .sort_values("absolute_change", ascending=False)
    )

    fig, ax = plt.subplots(figsize=(12, 7))

    bars = ax.barh(
        top_games["name"],
        top_games["absolute_change"],
        color="indianred",
    )

    ax.set_title("Top 10 Games by Absolute CCU Decline")
    ax.set_xlabel("Change in Average Daily Peak CCU")
    ax.set_ylabel("Game")
    ax.ticklabel_format(axis="x", style="plain")

    for bar, value in zip(bars, top_games["absolute_change"]):
        ax.annotate(
            f"{value:,.0f}",
            xy=(bar.get_width(), bar.get_y() + bar.get_height() / 2),
            xytext=(-5, 0),
            textcoords="offset points",
            va="center",
            ha="right",
            fontsize=9,
        )

    ax.grid(axis="x", linestyle="--", alpha=0.3)
    ax.set_axisbelow(True)

    fig.tight_layout()
    fig.savefig(OUTPUT_DIR / "activity-change-decline.png", dpi=150)
    plt.close(fig)


def plot_percentage_growth(df) -> None:
    top_games = (
        df.nlargest(10, "change_pct")
        .sort_values("change_pct")
    )

    fig, ax = plt.subplots(figsize=(12, 7))

    bars = ax.barh(
        top_games["name"],
        top_games["change_pct"],
        color="seagreen",
    )

    ax.set_title("Top 10 Games by CCU Growth Percentage")
    ax.set_xlabel("CCU Change (%)")
    ax.set_ylabel("Game")

    for bar, value in zip(bars, top_games["change_pct"]):
        ax.annotate(
            f"+{value:.1f}%",
            xy=(bar.get_width(), bar.get_y() + bar.get_height() / 2),
            xytext=(5, 0),
            textcoords="offset points",
            va="center",
            fontsize=9,
        )

    ax.grid(axis="x", linestyle="--", alpha=0.3)
    ax.set_axisbelow(True)

    fig.tight_layout()
    fig.savefig(OUTPUT_DIR / "activity-change-percentage.png", dpi=150)
    plt.close(fig)


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    df = load_data()

    plot_activity_group(df)
    plot_absolute_growth(df)
    plot_absolute_decline(df)
    plot_percentage_growth(df)

    print(f"Analyzed games: {len(df)}")
    print("Generated activity change charts:")
    print(OUTPUT_DIR / "activity-change-group.png")
    print(OUTPUT_DIR / "activity-change-growth.png")
    print(OUTPUT_DIR / "activity-change-decline.png")
    print(OUTPUT_DIR / "activity-change-percentage.png")


if __name__ == "__main__":
    main()
