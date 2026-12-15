
from pathlib import Path

import duckdb
import pandas as pd
from scipy.stats import skew


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATABASE_PATH = PROJECT_ROOT / "data" / "gamepulse.duckdb"
SQL_PATH = (
    PROJECT_ROOT
    / "src"
    / "analysis"
    / "game_performance_features.sql"
)

FEATURE_COLUMNS = [
    "avg_daily_peak_ccu",
    "peak_ccu",
    "ccu_volatility_pct",
    "activity_change_pct",
    "weekend_lift_pct",
]


def load_features():
    # Load feature data from SQL
    sql = SQL_PATH.read_text(encoding="utf-8")

    with duckdb.connect(str(DATABASE_PATH), read_only=True) as con:
        return con.execute(sql).fetchdf()


def inspect_skewness(df):
    print("\n=== 1. Feature Skewness ===")

    for col in FEATURE_COLUMNS:
        print(f"{col}: {skew(df[col]):.3f}")


def inspect_correlations(df):
    print("\n=== 2. Pearson Correlation ===")
    print(df[FEATURE_COLUMNS].corr(method="pearson").round(3))

    print("\n=== 3. Spearman Correlation ===")
    print(df[FEATURE_COLUMNS].corr(method="spearman").round(3))


def inspect_quantiles(df):
    print("\n=== 4. Feature Quantiles ===")

    quantiles = df[FEATURE_COLUMNS].quantile(
        [0, 0.01, 0.05, 0.25, 0.5, 0.75, 0.95, 0.99, 1]
    )

    print(quantiles.round(2))


def inspect_extreme_activity_change(df):
    print("\n=== 5. Highest Activity Change ===")

    columns = [
        "name",
        "early_avg_ccu",
        "late_avg_ccu",
        "activity_change_pct",
    ]

    print(
        df.nlargest(10, "activity_change_pct")[columns]
        .to_string(index=False)
    )


def inspect_extreme_weekend_lift(df):
    columns = [
        "name",
        "weekday_avg_ccu",
        "weekend_avg_ccu",
        "weekend_lift_pct",
    ]

    print("\n=== 6. Highest Weekend Lift ===")

    print(
        df.nlargest(10, "weekend_lift_pct")[columns]
        .to_string(index=False)
    )

    print("\n=== 7. Lowest Weekend Lift ===")

    print(
        df.nsmallest(10, "weekend_lift_pct")[columns]
        .to_string(index=False)
    )


def main():
    df = load_features()

    print("=== Game Performance Feature Inspection ===")
    print(f"Eligible games: {len(df)}")

    inspect_skewness(df)
    inspect_correlations(df)
    inspect_quantiles(df)
    inspect_extreme_activity_change(df)
    inspect_extreme_weekend_lift(df)


if __name__ == "__main__":
    main()
