
-- CCU Activity Change Analysis
-- Compare average daily peak CCU between the beginning and end
-- of the observation window.
-- Require at least 10 observed days in each period.

WITH game_activity AS (
    SELECT
        c.app_id,
        g.name,

        COUNT(
            CASE
                WHEN c.date BETWEEN DATE '2026-08-06'
                                AND DATE '2026-08-19'
                THEN 1
            END
        ) AS early_observed_days,

        AVG(
            CASE
                WHEN c.date BETWEEN DATE '2026-08-06'
                                AND DATE '2026-08-19'
                THEN c.max_players
            END
        ) AS early_avg_ccu,

        COUNT(
            CASE
                WHEN c.date BETWEEN DATE '2026-11-02'
                                AND DATE '2026-11-15'
                THEN 1
            END
        ) AS late_observed_days,

        AVG(
            CASE
                WHEN c.date BETWEEN DATE '2026-11-02'
                                AND DATE '2026-11-15'
                THEN c.max_players
            END
        ) AS late_avg_ccu

    FROM ccu_daily AS c
    LEFT JOIN games_index AS g
        ON c.app_id = g.app_id

    GROUP BY
        c.app_id,
        g.name
),

activity_change AS (
    SELECT
        app_id,
        name,
        early_observed_days,
        late_observed_days,
        early_avg_ccu,
        late_avg_ccu,

        late_avg_ccu - early_avg_ccu
            AS absolute_change,

        (late_avg_ccu - early_avg_ccu)
            / NULLIF(early_avg_ccu, 0) * 100
            AS change_pct

    FROM game_activity

    WHERE early_observed_days >= 10
      AND late_observed_days >= 10
      AND early_avg_ccu > 0
),

classified_games AS (
    SELECT
        *,
        CASE
            WHEN change_pct > 20 THEN 'Growth'
            WHEN change_pct < -20 THEN 'Decline'
            ELSE 'Stable'
        END AS activity_group

    FROM activity_change
)

SELECT
    app_id,
    name,
    early_observed_days,
    ROUND(early_avg_ccu, 2) AS early_avg_ccu,
    late_observed_days,
    ROUND(late_avg_ccu, 2) AS late_avg_ccu,
    ROUND(absolute_change, 2) AS absolute_change,
    ROUND(change_pct, 2) AS change_pct,
    activity_group

FROM classified_games

ORDER BY
    ABS(change_pct) DESC;
