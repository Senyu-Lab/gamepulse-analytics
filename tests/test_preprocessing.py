
from pathlib import Path

import pandas as pd

from src.data import preprocessing


EXPECTED_ROWS = {
    "games_index": 85041,
    "ccu_data": 193981,
    "health_tiers": 85020,
}


def test_load_all_datasets_row_counts():
    datasets = preprocessing.load_all_datasets()

    for name, expected_rows in EXPECTED_ROWS.items():
        assert len(datasets[name]) == expected_rows


def test_games_index_data_types():
    df = preprocessing.load_games_index()

    assert str(df["app_id"].dtype) == "Int64"
    assert str(df["name"].dtype) == "string"
    assert str(df["is_free"].dtype) == "boolean"
    assert pd.api.types.is_datetime64_any_dtype(
        df["release_date"]
    )


def test_ccu_data_types():
    df = preprocessing.load_ccu_data()

    assert str(df["app_id"].dtype) == "Int64"
    assert str(df["max_players"].dtype) == "Int64"
    assert pd.api.types.is_datetime64_any_dtype(df["date"])


def test_health_tiers_data_types():
    df = preprocessing.load_health_tiers()

    assert str(df["app_id"].dtype) == "Int64"
    assert str(df["current_players"].dtype) == "Int64"


def test_app_id_uniqueness():
    datasets = preprocessing.load_all_datasets()

    assert datasets["games_index"]["app_id"].is_unique
    assert datasets["health_tiers"]["app_id"].is_unique


def test_ccu_daily_key_uniqueness():
    df = preprocessing.load_ccu_data()

    assert not df.duplicated(
        subset=["app_id", "date"]
    ).any()


def test_export_processed_datasets(tmp_path, monkeypatch):
    monkeypatch.setattr(
        preprocessing,
        "PROJECT_ROOT",
        tmp_path,
    )

    preprocessing.export_processed_datasets()

    output_dir = tmp_path / "data" / "processed"

    expected_files = {
        "games-index.csv": 85041,
        "ccu-daily-top2000.csv": 193981,
        "health-tiers.csv": 85020,
    }

    for filename, expected_rows in expected_files.items():
        file_path = output_dir / filename

        assert file_path.exists()

        df = pd.read_csv(file_path)
        assert len(df) == expected_rows
