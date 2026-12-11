# GamePulse Analytics

**GamePulse Analytics** is a data analytics project focused on the Steam game ecosystem. It uses Python, SQL, DuckDB, and Matplotlib to explore game market characteristics, concurrent player activity, and differences in player activity patterns.

The project demonstrates an end-to-end analytics workflow, from raw data inspection and preprocessing to database construction, SQL analysis, visualization, and automated testing.

## Project Overview

The project focuses on six analytical areas:

- **Market Overview:** Compare free-to-play and paid games by game count, review volume, and positive review rate.
- **CCU Ranking:** Identify games with the highest observed peak concurrent players.
- **CCU Trend Analysis:** Examine changes in daily peak CCU across the observation period.
- **Moving Average Analysis:** Apply a 7-day moving average to smooth short-term fluctuations.
- **CCU Volatility Analysis:** Compare relative variation in daily peak CCU using the coefficient of variation.
- **Weekday vs. Weekend Analysis:** Compare daily peak CCU between weekdays and weekends.

## Technology Stack

| Technology | Purpose |
| --- | --- |
| Python | Data processing and project workflow |
| Pandas | CSV loading, data type conversion, and preprocessing |
| DuckDB | Local analytical database |
| SQL | Data querying and analytical calculations |
| Matplotlib | Data visualization |
| Pytest | Automated testing |

## Data Sources

The project uses three public datasets from [The Game Census](https://thegamecensus.com/).

| Dataset | Description |
| --- | --- |
| [Games Index](https://thegamecensus.com/data/games-index.csv) | Game metadata, release dates, free-to-play status, and review counts |
| [Daily CCU Top 2000](https://thegamecensus.com/data/ccu-daily-top2000.csv) | Daily peak concurrent player observations |
| [Health Tiers](https://thegamecensus.com/data/health-tiers.csv) | Game health tier information and current player fields |

Download the CSV files and place them in `data/raw/` using the original filenames:

```text
data/
└── raw/
    ├── games-index.csv
    ├── ccu-daily-top2000.csv
    └── health-tiers.csv
```

The raw datasets, processed CSV files, and DuckDB database are not included in this repository. They must be downloaded or generated locally.


### 1. Data Inspection

The project includes scripts for inspecting raw CSV files, including:

- Dataset dimensions and column names
- Missing values
- Duplicate identifiers
- Data type checks
- Relationships between datasets
- CCU date coverage and duplicate `(app_id, date)` keys

### 2. Data Preprocessing

Implemented in `src/data/preprocessing.py`.

The preprocessing workflow:

- Loads the three raw CSV datasets.
- Converts identifiers and count fields to nullable integer types.
- Converts text fields to Pandas string types.
- Converts the free-to-play indicator to a nullable Boolean type.
- Parses date fields using `pandas.to_datetime`.
- Exports processed CSV files to `data/processed/`.

### 3. Database Construction

Implemented in `src/data/build_database.py`.

The project uses DuckDB to create a local analytical database:

`data/gamepulse.duckdb`

Three tables are generated:

| Table | Source |
| --- | --- |
| `games_index` | `games-index.csv` |
| `ccu_daily` | `ccu-daily-top2000.csv` |
| `health_tiers` | `health-tiers.csv` |

Tables are created or replaced when the database build process is executed again.

## Analysis Results

The following results are based on the dataset snapshot used in this project. They may change when the source datasets are updated.

### 1. Free-to-Play vs. Paid Games

The Games Index dataset contains **85,041 games**.

| Game Type | Game Count | Average Review Count | Positive Review Rate |
| --- | ---: | ---: | ---: |
| Paid | 68,948 | 2,043.10 | 87.30% |
| Free | 16,093 | 2,660.24 | 79.97% |

Key observations:

- Paid games account for approximately 81.1% of the dataset.
- Free games have a higher average review count in this snapshot.
- Paid games have a higher aggregate positive review rate.

The positive review rate is calculated as:

```text
SUM(total_positive)
------------------------------- × 100%
SUM(total_positive + total_negative)
```

This is an aggregate review ratio, not the simple average of individual game review rates. Review counts should not be interpreted as sales or revenue.

### 2. Peak CCU Ranking

The ranking identifies the games with the highest observed daily peak concurrent player counts.

![Top 10 Games by Peak CCU](docs/images/ccu-ranking.png)

The analysis also reports the number of observed days and average daily peak CCU, helping distinguish games with different observation coverage.

### 3. CCU Activity Trends

A 7-day moving average is used to smooth daily fluctuations and make broader activity patterns easier to compare.

![CCU Activity Trends](docs/images/ccu-trend.png)

The visualization compares three major Steam games:

- Counter-Strike 2
- Dota 2
- PUBG

The moving average is calculated using a 7-calendar-day window for each game.

### 4. CCU Volatility Analysis

The coefficient of variation (CV) is used to compare relative variation in daily peak CCU.

```text
CV = (Population Standard Deviation / Average Daily Peak CCU) × 100%
```

To improve comparability, the analysis includes games that meet both conditions:

- At least 90 observed days.
- Average daily peak CCU of at least 10,000.

The visualization compares the 10 games with the highest CV and the 10 games with the lowest CV.

![CCU Volatility Comparison](docs/images/ccu-volatility.png)

Selected observations from this dataset:

- The Outlast Trials: 133.97%.
- Path of Exile: 123.71%.
- Enshrouded: 114.83%.
- Wallpaper Engine: 5.23%.
- OBS Studio: 6.55%.
- Counter-Strike 2: 7.41%.

A higher CV indicates greater relative variation, not necessarily worse game performance. The dataset also includes Steam software products, such as Wallpaper Engine and OBS Studio, which are not conventional games.

### 5. Weekday vs. Weekend CCU Analysis

This analysis compares average daily peak CCU on weekdays (Monday–Friday) and weekends (Saturday–Sunday).

Weekend lift is calculated as:

```text
Weekend Lift =
(Weekend Average CCU - Weekday Average CCU)
-------------------------------------------- × 100%
          Weekday Average CCU
```

The analysis includes games with:

- At least 90 observed days.
- Observations on both weekdays and weekends.
- An average of weekday and weekend CCU of at least 10,000.

![Weekday vs. Weekend CCU Effect](docs/images/ccu-weekend-effect.png)

Selected observations:

- Path of Exile shows a weekend lift of +59.88%.
- Limbus Company shows a weekend lift of -7.26%.

These results describe differences between observed weekday and weekend daily peak CCU. They do not establish that weekends cause changes in player activity.


## Data Coverage and Limitations

The dataset snapshot used for the current analysis has the following characteristics:

| Dataset | Records |
| --- | ---: |
| Games Index | 85,041 |
| Daily CCU | 193,981 |
| Health Tiers | 85,020 |

The daily CCU observations cover **August 6, 2026 to November 15, 2026**, a period of 102 calendar days.

Important limitations:

- Daily CCU represents the maximum concurrent players observed for a game on a given day. It is not DAU.
- The CCU dataset contains daily Top 2000 observations, not complete histories for every Steam game.
- Games may have different numbers of observed days.
- Missing observations must not be interpreted as zero players.
- Review counts do not represent sales, revenue, or player retention.
- The analysis is descriptive and does not establish causal relationships.
- Volatility and weekday/weekend differences may be affected by sampling coverage and game-specific events.
- Games Index and Health Tiers are dataset snapshots; values may change when downloaded again.
- The project is not a real-time Steam monitoring dashboard.

## Future Improvements

Potential directions for further development include:

- Adding more robust data quality validation.
- Separating analytical queries from visualization code.
- Introducing additional game segmentation and time-series analysis.
- Improving reproducibility with versioned dataset snapshots.
- Expanding automated tests for analytical logic and edge cases.

## Author

**Senyu-Lab**

GitHub: [https://github.com/Senyu-Lab](https://github.com/Senyu-Lab)

---

**GamePulse Analytics** — Exploring the Steam game ecosystem through data.
