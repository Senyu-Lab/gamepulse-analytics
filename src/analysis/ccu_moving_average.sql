
WITH eligible_games AS (
    SELECT
        app_id,
        name,
        AVG(max_players) AS avg_ccu
    FROM ccu_daily
    LEFT JOIN games_index USING (app_id)
    GROUP BY app_id, name
    HAVING COUNT(*) >= 90
    ORDER BY avg_ccu DESC
    LIMIT 5
),

daily_activity AS (
    SELECT
        c.app_id,
        g.name,
        c.date,
        c.max_players
    FROM ccu_daily AS c
    INNER JOIN eligible_games AS g
        ON c.app_id = g.app_id
)

SELECT
    app_id,
    name,
    date,
    max_players,
    ROUND(
        AVG(max_players) OVER (
            PARTITION BY app_id
            ORDER BY date
            RANGE BETWEEN INTERVAL 6 DAYS PRECEDING
            AND CURRENT ROW
        ),
        2
    ) AS moving_avg_7d
FROM daily_activity
ORDER BY app_id, date;