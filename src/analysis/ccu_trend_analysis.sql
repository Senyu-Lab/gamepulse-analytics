
WITH game_activity AS (
    SELECT
        c.app_id,
        g.name,
        COUNT(*) AS observed_days,
        AVG(c.max_players) AS avg_daily_peak_ccu,
        MAX(c.max_players) AS max_daily_peak_ccu,
        MIN(c.max_players) AS min_daily_peak_ccu
    FROM ccu_daily AS c
    LEFT JOIN games_index AS g
        ON c.app_id = g.app_id
    GROUP BY c.app_id, g.name
)

SELECT
    app_id,
    name,
    observed_days,
    ROUND(avg_daily_peak_ccu, 2) AS avg_daily_peak_ccu,
    max_daily_peak_ccu,
    min_daily_peak_ccu,
    ROUND(
        100.0 * (max_daily_peak_ccu - min_daily_peak_ccu)
        / NULLIF(avg_daily_peak_ccu, 0),
        2
    ) AS activity_range_pct
FROM game_activity
WHERE observed_days >= 90
ORDER BY avg_daily_peak_ccu DESC
LIMIT 20;
