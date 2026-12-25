
import json
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler


PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATABASE_PATH = PROJECT_ROOT / "data" / "gamepulse.duckdb"
SQL_PATH = PROJECT_ROOT / "src" / "analysis" / "game_performance_features.sql"
OUTPUT_DIR = PROJECT_ROOT / "data" / "processed" / "clustering"

RAW_FEATURE_COLUMNS = [
    "avg_daily_peak_ccu",
    "peak_ccu",
    "ccu_volatility_pct",
    "activity_change_pct",
    "weekend_lift_pct",
]

FEATURE_COLUMNS = [
    "avg_daily_peak_ccu_log",
    "ccu_volatility_pct_log",
    "activity_change_pct_clipped",
    "weekend_lift_pct_clipped",
]

LOWER_QUANTILE = 0.01
UPPER_QUANTILE = 0.99


def load_features():
    if not DATABASE_PATH.exists():
        raise FileNotFoundError(f"Database not found: {DATABASE_PATH}")

    if not SQL_PATH.exists():
        raise FileNotFoundError(f"SQL file not found: {SQL_PATH}")

    sql = SQL_PATH.read_text(encoding="utf-8")

    with duckdb.connect(
        str(DATABASE_PATH),
        read_only=True,
    ) as connection:
        df = connection.execute(sql).fetchdf()

    if df.empty:
        raise ValueError("Feature query returned no data.")

    required_columns = ["app_id", "name"] + RAW_FEATURE_COLUMNS

    missing_columns = [
        column
        for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    if df["app_id"].duplicated().any():
        raise ValueError("Duplicate app_id values found.")

    return df


def validate_features(df):
    feature_data = df[RAW_FEATURE_COLUMNS]

    if feature_data.isna().any().any():
        raise ValueError("Missing values found in raw features.")

    if not np.isfinite(feature_data.to_numpy(dtype=float)).all():
        raise ValueError("Infinite values found in raw features.")

    if (df["avg_daily_peak_ccu"] < 0).any():
        raise ValueError("Average CCU contains negative values.")

    if (df["avg_daily_peak_ccu"] == 0).any():
        raise ValueError("Average CCU contains zero values.")


def engineer_features(df):
    validate_features(df)

    processed_df = df[["app_id", "name"]].copy()

    # Log transformation for game activity scale
    processed_df["avg_daily_peak_ccu_log"] = np.log1p(
        df["avg_daily_peak_ccu"]
    )

    # Log transformation for volatility
    processed_df["ccu_volatility_pct_log"] = np.log1p(
        df["ccu_volatility_pct"]
    )

    # Winsorization using the 1st and 99th percentiles
    clipping_metadata = {}

    for column in [
        "activity_change_pct",
        "weekend_lift_pct",
    ]:
        lower_bound = float(
            df[column].quantile(LOWER_QUANTILE)
        )

        upper_bound = float(
            df[column].quantile(UPPER_QUANTILE)
        )

        output_column = f"{column}_clipped"

        processed_df[output_column] = df[column].clip(
            lower=lower_bound,
            upper=upper_bound,
        )

        clipping_metadata[column] = {
            "lower_quantile": LOWER_QUANTILE,
            "upper_quantile": UPPER_QUANTILE,
            "lower_bound": lower_bound,
            "upper_bound": upper_bound,
        }

    processed_features = processed_df[FEATURE_COLUMNS].copy()

    if not np.isfinite(
        processed_features.to_numpy(dtype=float)
    ).all():
        raise ValueError(
            "Non-finite values found after feature engineering."
        )

    # Standardize all four clustering features
    scaler = StandardScaler()

    scaled_values = scaler.fit_transform(processed_features)

    scaled_df = pd.DataFrame(
        scaled_values,
        columns=[
            f"{column}_scaled"
            for column in FEATURE_COLUMNS
        ],
        index=processed_df.index,
    )

    scaled_df.insert(0, "name", df["name"])
    scaled_df.insert(0, "app_id", df["app_id"])

    scaler_metadata = {
        "mean": {
            column: float(value)
            for column, value in zip(
                FEATURE_COLUMNS,
                scaler.mean_,
            )
        },
        "scale": {
            column: float(value)
            for column, value in zip(
                FEATURE_COLUMNS,
                scaler.scale_,
            )
        },
        "variance": {
            column: float(value)
            for column, value in zip(
                FEATURE_COLUMNS,
                scaler.var_,
            )
        },
    }

    metadata = {
        "sample_count": len(df),
        "raw_feature_columns": RAW_FEATURE_COLUMNS,
        "clustering_feature_columns": FEATURE_COLUMNS,
        "removed_feature": "peak_ccu",
        "removed_feature_reason": (
            "Highly correlated with avg_daily_peak_ccu."
        ),
        "log_transform": {
        "columns": [
            "avg_daily_peak_ccu",
            "ccu_volatility_pct",
        ],
        "method": "numpy.log1p",
    },
        "clipping": clipping_metadata,
        "standard_scaler": scaler_metadata,
    }

    return processed_df, scaled_df, metadata, scaler


def export_results(
    raw_df,
    processed_df,
    scaled_df,
    metadata,
):
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    raw_path = OUTPUT_DIR / "game_features_raw.csv"
    processed_path = OUTPUT_DIR / "game_features_processed.csv"
    scaled_path = OUTPUT_DIR / "game_features_scaled.csv"
    metadata_path = OUTPUT_DIR / "feature_engineering_metadata.json"

    raw_df.to_csv(
        raw_path,
        index=False,
        encoding="utf-8-sig",
    )

    processed_df.to_csv(
        processed_path,
        index=False,
        encoding="utf-8-sig",
    )

    scaled_df.to_csv(
        scaled_path,
        index=False,
        encoding="utf-8-sig",
    )

    with metadata_path.open("w", encoding="utf-8") as file:
        json.dump(
            metadata,
            file,
            ensure_ascii=False,
            indent=4,
        )

    print("\nExport completed:")
    print(f"Raw features: {raw_path}")
    print(f"Processed features: {processed_path}")
    print(f"Scaled features: {scaled_path}")
    print(f"Metadata: {metadata_path}")


def print_feature_summary(
    raw_df,
    processed_df,
    scaled_df,
):
    print("\nFeature Engineering Summary")
    print("=" * 60)

    print(f"Number of games: {len(raw_df)}")

    print("\nRaw feature statistics:")
    print(raw_df[RAW_FEATURE_COLUMNS].describe().round(3))

    print("\nProcessed feature statistics:")
    print(processed_df[FEATURE_COLUMNS].describe().round(3))

    scaled_columns = [
        f"{column}_scaled"
        for column in FEATURE_COLUMNS
    ]

    print("\nScaled feature statistics:")
    print(scaled_df[scaled_columns].describe().round(3))

    print("\nScaled feature means:")
    print(scaled_df[scaled_columns].mean().round(6))

    print("\nScaled feature standard deviations:")
    print(scaled_df[scaled_columns].std(ddof=0).round(6))


def main():
    print("Loading game performance features...")

    raw_df = load_features()

    print(f"Loaded games: {len(raw_df)}")

    processed_df, scaled_df, metadata, scaler = (
        engineer_features(raw_df)
    )

    print_feature_summary(
        raw_df,
        processed_df,
        scaled_df,
    )

    export_results(
        raw_df,
        processed_df,
        scaled_df,
        metadata,
    )

    print("\nFeature engineering completed successfully.")


if __name__ == "__main__":
    main()
