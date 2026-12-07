# GamePulse Analytics

GamePulse Analytics is a game data analytics project based on public Steam datasets. It explores game market characteristics, player activity, and game performance using Python, SQL, and data visualization.

## Project Overview

The project builds a reproducible data analytics pipeline from raw CSV datasets to processed data, a DuckDB database, SQL analysis, and visual reports.

The current analysis focuses on:

- Free-to-play and paid game market comparisons
- Review volume and positive review rates
- Peak concurrent player rankings
- CCU activity trends using a 7-day moving average
- CCU volatility comparisons
- Weekday vs. weekend CCU comparisons
- Data quality and sampling limitations

## Data Sources

The project uses public Steam datasets from The Game Census:

- [Games Index](https://thegamecensus.com/data/games-index.csv)
- [Daily CCU Top 2000](https://thegamecensus.com/data/ccu-daily-top2000.csv)
- [Health Tiers](https://thegamecensus.com/data/health-tiers.csv)

Download the datasets and place them in `data/raw/` using their original filenames.

Raw datasets, processed CSV files, and the local database are not included in the repository.

## Data Pipeline

```text
Raw CSV datasets
      |
      v
Pandas preprocessing
      |
      v
Processed CSV datasets
      |
      v
DuckDB database
      |
      v
SQL analysis
      |
      v
Matplotlib visualization
```

## Analysis Results

### Free vs. Paid Games

The analyzed games-index dataset contains 85,041 games.

| Game Type | Game Count | Avg. Review Count | Positive Review Rate |
| --- | ---: | ---: | ---: |
| Paid | 68,948 | 2,043.10 | 87.30% |
| Free | 16,093 | 2,660.24 | 79.97% |

Key observations:

- Paid games account for approximately 81.1% of the dataset.
- Free games have a higher average review count in this dataset.
- Paid games have a higher aggregate positive review rate.

The positive review rate is calculated using total positive reviews divided by total reviews. These results describe the dataset and do not establish causality.

### Top 10 Games by Peak CCU

![Top 10 Games by Peak CCU](docs/images/ccu-ranking.png)

The ranking shows the highest observed concurrent player counts within the dataset's sampling window.

The analysis also considers observed days and average daily peak CCU to distinguish games with different sampling coverage.

### CCU Activity Trends

The following chart compares the 7-day moving average of daily peak concurrent players for three major Steam games.

![CCU Activity Trends](docs/images/ccu-trend.png)

### CCU Volatility Analysis

![CCU Volatility Comparison](docs/images/ccu-volatility.png)

This analysis compares games with relatively high and low variation in their daily peak concurrent player counts.

Volatility is measured using the coefficient of variation (CV):

`CV = (Population Standard Deviation / Average Daily Peak CCU) × 100%`

To improve comparability, the analysis includes games with at least 90 observed days and an average daily peak CCU of at least 10,000. It then selects the 10 games with the highest CV and the 10 games with the lowest CV.

Key observations from the current dataset:

- The Outlast Trials has the highest CV among the selected games at 133.97%.
- Path of Exile and Enshrouded also show high relative volatility, at 123.71% and 114.83%.
- Wallpaper Engine has the lowest CV at 5.23%, followed by OBS Studio at 6.55% and Counter-Strike 2 at 7.41%.
- Counter-Strike 2 combines a high average daily peak CCU with relatively low variation during the observation window.

A higher CV indicates greater relative variation, not necessarily worse game performance. Updates, promotions, seasonal events, and product lifecycle stages may influence CCU patterns; this analysis does not identify the cause of individual fluctuations.

### Weekday vs. Weekend CCU Analysis

![Weekday vs. Weekend CCU Effect](docs/images/ccu-weekend-effect.png)

This analysis compares each game's average daily peak CCU on weekdays (Monday–Friday) and weekends (Saturday–Sunday). Weekend lift is calculated as:

`Weekend Lift = (Weekend Average Daily Peak CCU - Weekday Average Daily Peak CCU) / Weekday Average Daily Peak CCU × 100%`

The comparison includes games with at least 90 observed days, observations on both weekdays and weekends, and an average of the weekday and weekend CCU averages of at least 10,000. The visualization highlights the 10 games with the highest weekend lift and the 10 games with the lowest weekend lift.

In the current dataset, Path of Exile shows the largest weekend increase among the selected games (+59.88%), while Limbus Company shows the largest decrease (-7.26%). These are descriptive differences in daily peak CCU, not evidence that weekends cause changes in player activity.

## Data Coverage and Freshness

- The CCU analysis covers daily observations from August 6, 2026 to November 15, 2026 (102 calendar days).
- The CCU dataset contains daily Top 2000 observations, not complete player histories for all Steam games.
- Games Index and Health Tiers are analyzed as dataset snapshots. Their values may change in future downloads.
- The analysis reflects the downloaded datasets and is not a real-time Steam dashboard.
- Results may differ when the source datasets are updated or downloaded again.

## Data Limitations

- CCU refers to the maximum concurrent players recorded for a game on a given day. It is not DAU.
- The CCU dataset contains daily Top 2000 observations rather than complete histories for every Steam game.
- Games can have different numbers of observed days.
- Missing observations do not imply zero players.
- Review counts are not equivalent to sales, revenue, or player retention.
- CCU volatility and weekday/weekend differences are descriptive and do not establish why player activity changes.
- Weekday/weekend comparisons use observed daily peak CCU values and may be affected by game-specific sampling coverage.
- The volatility comparison may include software products listed on Steam that are not conventional games.

## Version

v1.0.0 — Initial release

The project has since been extended with CCU activity trend and volatility analyses, alongside the original data preprocessing, DuckDB integration, SQL analysis, and visualizations.
