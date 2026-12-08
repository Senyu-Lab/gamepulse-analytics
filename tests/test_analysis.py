
from pathlib import Path

import duckdb


PROJECT_ROOT = Path(__file__).resolve().parents[1]
ANALYSIS_DIR = PROJECT_ROOT / "src" / "analysis"
DATABASE_PATH = PROJECT_ROOT / "data" / "gamepulse.duckdb"

SQL_FILES = [
    "market_overview.sql",
    "ccu_ranking.sql",
    "ccu_trend_analysis.sql",
    "ccu_moving_average.sql",
    "ccu_volatility_analysis.sql",
    "ccu_weekend_analysis.sql",
]


def test_analysis_sql_files_exist():
    for filename in SQL_FILES:
        assert (ANALYSIS_DIR / filename).exists()


def test_analysis_sql_execution():
    with duckdb.connect(str(DATABASE_PATH), read_only=True) as conn:
        for filename in SQL_FILES:
            sql_path = ANALYSIS_DIR / filename
            sql = sql_path.read_text(encoding="utf-8")

            result = conn.execute(sql).fetchdf()

            assert not result.empty, (
                f"{filename} returned an empty result"
            )

            assert len(result.columns) > 0, (
                f"{filename} returned no columns"
            )
