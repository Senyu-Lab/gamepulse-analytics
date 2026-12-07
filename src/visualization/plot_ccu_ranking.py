
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATABASE_PATH = PROJECT_ROOT / "data" / "gamepulse.duckdb"
ANALYSIS_DIR = PROJECT_ROOT / "src" / "analysis"
OUTPUT_DIR = PROJECT_ROOT / "docs" / "images"

RANKING_SQL_PATH = ANALYSIS_DIR / "ccu_ranking.sql"


TREND_SQL = """
SELECT
    c.app_id,
    g.name,
    c.date,
    c.max_players,
    ROUND(
        AVG(c.max_players) OVER (
            PARTITION BY c.app_id
            ORDER BY c.date
            RANGE BETWEEN INTERVAL 6 DAYS PRECEDING
            AND CURRENT ROW
        ),
        2
    ) AS moving_avg_7d
FROM ccu_daily AS c
LEFT JOIN games_index AS g
    ON c.app_id = g.app_id
WHERE c.app_id IN (730, 570, 578080)
ORDER BY c.app_id, c.date
"""


VOLATILITY_SQL = """
WITH game_stats AS (
    SELECT
        c.app_id,
        g.name,
        COUNT(*) AS observed_days,
        AVG(c.max_players) AS avg_daily_peak_ccu,
        STDDEV_POP(c.max_players) AS stddev_ccu,
        MAX(c.max_players) AS max_daily_peak_ccu,
        MIN(c.max_players) AS min_daily_peak_ccu
    FROM ccu_daily AS c
    LEFT JOIN games_index AS g
        ON c.app_id = g.app_id
    GROUP BY
        c.app_id,
        g.name
    HAVING COUNT(*) >= 90
),

volatility AS (
    SELECT
        *,
        ROUND(
            stddev_ccu / NULLIF(avg_daily_peak_ccu, 0) * 100,
            2
        ) AS volatility_pct
    FROM game_stats
    WHERE avg_daily_peak_ccu >= 10000
),

ranked_games AS (
    SELECT
        *,
        ROW_NUMBER() OVER (
            ORDER BY volatility_pct DESC
        ) AS high_rank,
        ROW_NUMBER() OVER (
            ORDER BY volatility_pct ASC
        ) AS low_rank
    FROM volatility
)

SELECT
    app_id,
    name,
    observed_days,
    ROUND(avg_daily_peak_ccu, 2) AS avg_daily_peak_ccu,
    ROUND(stddev_ccu, 2) AS stddev_ccu,
    max_daily_peak_ccu,
    min_daily_peak_ccu,
    volatility_pct,
    CASE
        WHEN high_rank <= 10 THEN 'High Volatility'
        WHEN low_rank <= 10 THEN 'Low Volatility'
    END AS volatility_group
FROM ranked_games
WHERE high_rank <= 10 OR low_rank <= 10
ORDER BY volatility_pct DESC
"""


WEEKEND_SQL = """
WITH daily_activity AS (
    SELECT
        c.app_id,
        g.name,
        CAST(c.date AS DATE) AS activity_date,
        c.max_players,
        CASE
            WHEN DAYOFWEEK(CAST(c.date AS DATE)) IN (0, 6)
                THEN 'Weekend'
            ELSE 'Weekday'
        END AS day_type
    FROM ccu_daily AS c
    LEFT JOIN games_index AS g
        ON c.app_id = g.app_id
),

game_stats AS (
    SELECT
        app_id,
        name,
        COUNT(*) AS observed_days,

        COUNT(*) FILTER (
            WHERE day_type = 'Weekday'
        ) AS weekday_days,

        COUNT(*) FILTER (
            WHERE day_type = 'Weekend'
        ) AS weekend_days,

        AVG(max_players) FILTER (
            WHERE day_type = 'Weekday'
        ) AS weekday_avg_ccu,

        AVG(max_players) FILTER (
            WHERE day_type = 'Weekend'
        ) AS weekend_avg_ccu

    FROM daily_activity
    GROUP BY app_id, name
),

eligible_games AS (
    SELECT
        *,
        weekend_avg_ccu - weekday_avg_ccu AS ccu_difference,

        100.0 * (weekend_avg_ccu - weekday_avg_ccu)
        / NULLIF(weekday_avg_ccu, 0) AS weekend_lift_pct

    FROM game_stats
    WHERE observed_days >= 90
        AND weekday_days > 0
        AND weekend_days > 0
        AND (weekday_avg_ccu + weekend_avg_ccu) / 2 >= 10000
),

ranked_games AS (
    SELECT
        *,
        ROW_NUMBER() OVER (
            ORDER BY weekend_lift_pct DESC, app_id
        ) AS high_rank,

        ROW_NUMBER() OVER (
            ORDER BY weekend_lift_pct ASC, app_id
        ) AS low_rank

    FROM eligible_games
)

SELECT
    app_id,
    name,
    observed_days,
    weekday_days,
    weekend_days,
    ROUND(weekday_avg_ccu, 2) AS weekday_avg_ccu,
    ROUND(weekend_avg_ccu, 2) AS weekend_avg_ccu,
    ROUND(ccu_difference, 2) AS ccu_difference,
    ROUND(weekend_lift_pct, 2) AS weekend_lift_pct,

    CASE
        WHEN high_rank <= 10 THEN 'Highest Weekend Lift'
        WHEN low_rank <= 10 THEN 'Lowest Weekend Lift'
    END AS weekend_group

FROM ranked_games
WHERE high_rank <= 10 OR low_rank <= 10
ORDER BY weekend_lift_pct
"""


def load_data():
    with duckdb.connect(str(DATABASE_PATH), read_only=True) as conn:
        ranking_df = conn.execute(
            RANKING_SQL_PATH.read_text(encoding="utf-8")
        ).fetchdf()

        trend_df = conn.execute(TREND_SQL).fetchdf()

        volatility_df = conn.execute(VOLATILITY_SQL).fetchdf()

        weekend_df = conn.execute(WEEKEND_SQL).fetchdf()

    return ranking_df, trend_df, volatility_df, weekend_df


def plot_ccu_ranking(df) -> None:
    df = df.sort_values("peak_ccu")

    fig, ax = plt.subplots(figsize=(11, 6))

    ax.barh(df["name"], df["peak_ccu"])
    ax.set_title("Top 10 Games by Peak CCU")
    ax.set_xlabel("Peak concurrent players")
    ax.set_ylabel("Game")
    ax.ticklabel_format(axis="x", style="plain")

    fig.tight_layout()
    fig.savefig(OUTPUT_DIR / "ccu-ranking.png", dpi=150)
    plt.close(fig)


def plot_ccu_trend(df) -> None:
    fig, ax = plt.subplots(figsize=(12, 6))

    for app_id, game_df in df.groupby("app_id"):
        game_name = game_df["name"].iloc[0]

        ax.plot(
            game_df["date"],
            game_df["moving_avg_7d"],
            label=game_name,
        )

    ax.set_title("7-Day Moving Average of Daily Peak CCU")
    ax.set_xlabel("Date")
    ax.set_ylabel("Average Concurrent Players")
    ax.legend()
    ax.ticklabel_format(axis="y", style="plain")

    fig.tight_layout()
    fig.savefig(OUTPUT_DIR / "ccu-trend.png", dpi=150)
    plt.close(fig)


def plot_ccu_volatility(df) -> None:
    df = df.sort_values("volatility_pct")

    colors = df["volatility_group"].map({
        "High Volatility": "indianred",
        "Low Volatility": "steelblue",
    })

    fig, ax = plt.subplots(figsize=(12, 8))

    ax.barh(
        df["name"],
        df["volatility_pct"],
        color=colors,
    )

    ax.set_title("CCU Volatility Comparison")
    ax.set_xlabel("Volatility (Coefficient of Variation, %)")
    ax.set_ylabel("Game")

    legend_items = [
        Patch(facecolor="indianred", label="High Volatility"),
        Patch(facecolor="steelblue", label="Low Volatility"),
    ]

    ax.legend(handles=legend_items)
    ax.grid(axis="x", linestyle="--", alpha=0.3)

    fig.tight_layout()
    fig.savefig(OUTPUT_DIR / "ccu-volatility.png", dpi=150)
    plt.close(fig)


def plot_ccu_weekend_effect(df) -> None:
    df = df.sort_values("weekend_lift_pct")

    colors = df["weekend_lift_pct"].apply(
        lambda value: "steelblue" if value >= 0 else "indianred"
    )

    fig, ax = plt.subplots(figsize=(12, 9))

    bars = ax.barh(
        df["name"],
        df["weekend_lift_pct"],
        color=colors,
    )

    ax.axvline(0, color="black", linewidth=1)

    ax.set_title("Highest and Lowest Weekend Lift in Daily Peak CCU")
    ax.set_xlabel("Weekend Lift (%)")
    ax.set_ylabel("Game")

    min_value = min(0, df["weekend_lift_pct"].min())
    max_value = max(0, df["weekend_lift_pct"].max())
    value_range = max_value - min_value
    padding = max(value_range * 0.15, 2)

    ax.set_xlim(min_value - padding, max_value + padding)

    for bar, value in zip(bars, df["weekend_lift_pct"]):
        offset = 5 if value >= 0 else -5

        ax.annotate(
            f"{value:+.2f}%",
            xy=(value, bar.get_y() + bar.get_height() / 2),
            xytext=(offset, 0),
            textcoords="offset points",
            va="center",
            ha="left" if value >= 0 else "right",
            fontsize=9,
        )

    legend_items = [
        Patch(facecolor="steelblue", label="Weekend CCU Higher"),
        Patch(facecolor="indianred", label="Weekend CCU Lower"),
    ]

    ax.legend(handles=legend_items, loc="lower right")
    ax.grid(axis="x", linestyle="--", alpha=0.3)
    ax.set_axisbelow(True)

    fig.tight_layout()
    fig.savefig(OUTPUT_DIR / "ccu-weekend-effect.png", dpi=150)
    plt.close(fig)


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    ranking_df, trend_df, volatility_df, weekend_df = load_data()

    plot_ccu_ranking(ranking_df)
    plot_ccu_trend(trend_df)
    plot_ccu_volatility(volatility_df)
    plot_ccu_weekend_effect(weekend_df)

    print("Generated:")
    print(OUTPUT_DIR / "ccu-ranking.png")
    print(OUTPUT_DIR / "ccu-trend.png")
    print(OUTPUT_DIR / "ccu-volatility.png")
    print(OUTPUT_DIR / "ccu-weekend-effect.png")


if __name__ == "__main__":
    main()
