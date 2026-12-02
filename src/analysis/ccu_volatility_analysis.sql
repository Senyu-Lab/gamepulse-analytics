
-- CCU Volatility Analysis
-- Compare the 10 most volatile and 10 most stable games.
-- Only include games with at least 90 observed days
-- and an average daily peak CCU of at least 10,000.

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
        STDDEV_POP(max_daily_peak_ccu) OVER (
            PARTITION BY app_id
        ) AS unused_placeholder,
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
ORDER BY volatility_pct DESC;
