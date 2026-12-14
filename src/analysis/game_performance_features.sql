
-- Game Performance Segmentation
-- Extract five behavioral features for game clustering.
--
-- Features:
-- 1. Average daily peak CCU
-- 2. Peak daily CCU
-- 3. CCU volatility (CV)
-- 4. Activity change percentage
-- 5. Weekend lift percentage
--
-- Observation window:
-- 2026-08-06 to 2026-11-15

WITH daily_activity AS (
    SELECT
        c.app_id,
        g.name,
        CAST(c.date AS DATE) AS activity_date,
        c.max_players,

        CASE
            WHEN CAST(c.date AS DATE)
                BETWEEN DATE '2026-08-06'
                    AND DATE '2026-08-19'
            THEN 'Early'

            WHEN CAST(c.date AS DATE)
                BETWEEN DATE '2026-11-02'
                    AND DATE '2026-11-15'
            THEN 'Late'

            ELSE 'Middle'
        END AS period,

        CASE
            WHEN DAYOFWEEK(CAST(c.date AS DATE)) IN (0, 6)
                THEN 'Weekend'
            ELSE 'Weekday'
        END AS day_type

    FROM ccu_daily AS c
    LEFT JOIN games_index AS g
        ON c.app_id = g.app_id

    WHERE CAST(c.date AS DATE)
        BETWEEN DATE '2026-08-06'
            AND DATE '2026-11-15'
),

game_features AS (
    SELECT
        app_id,
        name,

        COUNT(*) AS observed_days,

        AVG(max_players) AS avg_daily_peak_ccu,

        MAX(max_players) AS peak_ccu,

        STDDEV_POP(max_players)
            / NULLIF(AVG(max_players), 0) * 100
            AS ccu_volatility_pct,

        COUNT(*) FILTER (
            WHERE period = 'Early'
        ) AS early_observed_days,

        AVG(max_players) FILTER (
            WHERE period = 'Early'
        ) AS early_avg_ccu,

        COUNT(*) FILTER (
            WHERE period = 'Late'
        ) AS late_observed_days,

        AVG(max_players) FILTER (
            WHERE period = 'Late'
        ) AS late_avg_ccu,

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

    GROUP BY
        app_id,
        name
),

calculated_features AS (
    SELECT
        *,

        (late_avg_ccu - early_avg_ccu)
            / NULLIF(early_avg_ccu, 0) * 100
            AS activity_change_pct,

        (weekend_avg_ccu - weekday_avg_ccu)
            / NULLIF(weekday_avg_ccu, 0) * 100
            AS weekend_lift_pct

    FROM game_features
)

SELECT
    app_id,
    name,
    observed_days,

    ROUND(avg_daily_peak_ccu, 2)
        AS avg_daily_peak_ccu,

    peak_ccu,

    ROUND(ccu_volatility_pct, 2)
        AS ccu_volatility_pct,

    early_observed_days,
    late_observed_days,

    ROUND(activity_change_pct, 2)
        AS activity_change_pct,

    weekday_days,
    weekend_days,

    ROUND(weekend_lift_pct, 2)
        AS weekend_lift_pct

FROM calculated_features

WHERE observed_days >= 90
    AND early_observed_days >= 10
    AND late_observed_days >= 10
    AND weekday_days > 0
    AND weekend_days > 0
    AND avg_daily_peak_ccu > 0
    AND early_avg_ccu > 0
    AND weekday_avg_ccu > 0

ORDER BY avg_daily_peak_ccu DESC;
