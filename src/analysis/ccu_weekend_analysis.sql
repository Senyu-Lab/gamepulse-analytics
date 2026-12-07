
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
)

SELECT
    app_id,
    name,
    observed_days,
    weekday_days,
    weekend_days,

    ROUND(weekday_avg_ccu, 2) AS weekday_avg_ccu,
    ROUND(weekend_avg_ccu, 2) AS weekend_avg_ccu,

    ROUND(
        weekend_avg_ccu - weekday_avg_ccu,
        2
    ) AS ccu_difference,

    ROUND(
        100.0 * (weekend_avg_ccu - weekday_avg_ccu)
        / NULLIF(weekday_avg_ccu, 0),
        2
    ) AS weekend_lift_pct

FROM game_stats

WHERE observed_days >= 90
    AND weekday_days > 0
    AND weekend_days > 0
    AND (weekday_avg_ccu + weekend_avg_ccu) / 2 >= 10000

ORDER BY weekend_lift_pct DESC;
