
import pandas as pd
import duckdb

from src.data import build_database


def create_test_csv_files(directory):
    directory.mkdir(parents=True, exist_ok=True)

    pd.DataFrame({
        "app_id": [730, 570, 578080],
        "name": ["Counter-Strike 2", "Dota 2", "PUBG"],
    }).to_csv(directory / "games-index.csv", index=False)

    pd.DataFrame({
        "app_id": [730, 730, 570],
        "date": ["2026-11-01", "2026-11-02", "2026-11-01"],
        "max_players": [100, 120, 80],
    }).to_csv(directory / "ccu-daily-top2000.csv", index=False)

    pd.DataFrame({
        "app_id": [730, 570],
        "slug": ["counter-strike-2", "dota-2"],
        "tier": ["high", "high"],
        "current_players": [100, 80],
    }).to_csv(directory / "health-tiers.csv", index=False)


def setup_test_environment(tmp_path, monkeypatch):
    processed_dir = tmp_path / "data" / "processed"
    database_path = tmp_path / "data" / "test.duckdb"

    create_test_csv_files(processed_dir)

    monkeypatch.setattr(
        build_database,
        "PROCESSED_DIR",
        processed_dir,
    )
    monkeypatch.setattr(
        build_database,
        "DATABASE_PATH",
        database_path,
    )

    return database_path


def test_build_database_creates_database(tmp_path, monkeypatch):
    database_path = setup_test_environment(
        tmp_path,
        monkeypatch,
    )

    build_database.build_database()

    assert database_path.exists()


def test_build_database_creates_all_tables(tmp_path, monkeypatch):
    database_path = setup_test_environment(
        tmp_path,
        monkeypatch,
    )

    build_database.build_database()

    with duckdb.connect(str(database_path)) as conn:
        tables = conn.execute(
            "SHOW TABLES"
        ).fetchdf()["name"].tolist()

    assert set(tables) == {
        "games_index",
        "ccu_daily",
        "health_tiers",
    }


def test_build_database_row_counts(tmp_path, monkeypatch):
    database_path = setup_test_environment(
        tmp_path,
        monkeypatch,
    )

    build_database.build_database()

    expected_rows = {
        "games_index": 3,
        "ccu_daily": 3,
        "health_tiers": 2,
    }

    with duckdb.connect(str(database_path)) as conn:
        for table_name, expected_count in expected_rows.items():
            actual_count = conn.execute(
                f"SELECT COUNT(*) FROM {table_name}"
            ).fetchone()[0]

            assert actual_count == expected_count


def test_build_database_rebuilds_tables(tmp_path, monkeypatch):
    database_path = setup_test_environment(
        tmp_path,
        monkeypatch,
    )

    build_database.build_database()

    # Modify source data and rebuild
    games_file = (
        build_database.PROCESSED_DIR / "games-index.csv"
    )

    pd.DataFrame({
        "app_id": [730, 570],
        "name": ["Counter-Strike 2", "Dota 2"],
    }).to_csv(games_file, index=False)

    build_database.build_database()

    with duckdb.connect(str(database_path)) as conn:
        count = conn.execute(
            "SELECT COUNT(*) FROM games_index"
        ).fetchone()[0]

    assert count == 2


def test_build_database_missing_file_raises_error(
    tmp_path,
    monkeypatch,
):
    database_path = setup_test_environment(
        tmp_path,
        monkeypatch,
    )

    missing_file = (
        build_database.PROCESSED_DIR / "health-tiers.csv"
    )
    missing_file.unlink()

    try:
        build_database.build_database()
        assert False, "Expected FileNotFoundError"
    except FileNotFoundError:
        pass
