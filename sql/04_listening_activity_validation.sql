USE music_listening_analytics;
GO

--- Listening Activity ---

--- Data Validation ---
SELECT
    COUNT(*) AS Total_Records,

    SUM(CASE
        WHEN from_ts IS NULL
          OR to_ts IS NULL
          OR listen_count IS NULL
          OR time_range IS NULL
        THEN 1 ELSE 0
    END) AS Missing_Values,

    COUNT(*) - COUNT(DISTINCT CONCAT(
        from_ts, '|', to_ts, '|', listen_count, '|', time_range
    )) AS Duplicate_Rows,

    COUNT(*) - COUNT(DISTINCT from_ts) AS Duplicate_Monthly_Records

FROM dbo.listening_activity

WHERE from_ts >= DATEDIFF(SECOND, '1970-01-01', '2025-01-01')
  AND from_ts <  DATEDIFF(SECOND, '1970-01-01', '2026-11-01');


--- Summary ---
SELECT
    FORMAT(
        MIN(DATEADD(SECOND, from_ts, '1970-01-01')),
        'yyyy-MM'
    ) AS First_Month,

    FORMAT(
        MAX(DATEADD(SECOND, from_ts, '1970-01-01')),
        'yyyy-MM'
    ) AS Last_Month,

    COUNT(DISTINCT from_ts) AS Unique_Months,

    MIN(listen_count) AS Lowest_Listen_Count,

    MAX(listen_count) AS Highest_Listen_Count

FROM dbo.listening_activity

WHERE from_ts >= DATEDIFF(SECOND, '1970-01-01', '2025-01-01')
  AND from_ts <  DATEDIFF(SECOND, '1970-01-01', '2026-11-01');






--- Data Analysis ---

-- MONTHLY LISTENING ACTIVITY
WITH MonthlyActivity AS (
    SELECT
        YEAR(dt) AS Activity_Year,
        CONVERT(CHAR(7), dt, 120) AS Activity_Month, -- 'yyyy-MM'
        SUM(CAST(listen_count AS BIGINT)) AS Total_Listen_Count
    FROM (
        SELECT
            DATEADD(SECOND, CAST(from_ts AS BIGINT), CAST('1970-01-01 00:00:00' AS DATETIME2)) AS dt,
            listen_count
        FROM dbo.listening_activity
        WHERE from_ts >= DATEDIFF_BIG(SECOND, '1970-01-01', '2025-01-01')
          AND from_ts <  DATEDIFF_BIG(SECOND, '1970-01-01', '2026-11-01') -- 截至 2026 年 10 月底
    ) AS Src
    GROUP BY
        YEAR(dt),
        CONVERT(CHAR(7), dt, 120)
),
Ranked AS (
    SELECT
        Activity_Year,
        Activity_Month,
        Total_Listen_Count,
        ROW_NUMBER() OVER (PARTITION BY Activity_Year ORDER BY Total_Listen_Count DESC, Activity_Month ASC) AS rn_high,
        ROW_NUMBER() OVER (PARTITION BY Activity_Year ORDER BY Total_Listen_Count ASC,  Activity_Month ASC) AS rn_low
    FROM MonthlyActivity
)
SELECT
    Activity_Year,
    MAX(CASE WHEN rn_high = 1 THEN Activity_Month END)     AS Highest_Month,
    MAX(CASE WHEN rn_high = 1 THEN Total_Listen_Count END) AS Highest_Count,
    MAX(CASE WHEN rn_low  = 1 THEN Activity_Month END)     AS Lowest_Month,
    MAX(CASE WHEN rn_low  = 1 THEN Total_Listen_Count END) AS Lowest_Count
FROM Ranked
WHERE rn_high = 1 OR rn_low = 1
GROUP BY Activity_Year
ORDER BY Activity_Year;





--- Month-over-Month (MoM) Analysis ---
WITH MonthlyActivity AS (
    SELECT
        from_ts,

        FORMAT(
            DATEADD(SECOND, from_ts, '1970-01-01'),
            'yyyy-MM'
        ) AS Activity_Month,

        listen_count,

        LAG(listen_count) OVER (
            ORDER BY from_ts
        ) AS Previous_Month_Listen_Count

    FROM dbo.listening_activity

    WHERE from_ts >= DATEDIFF(SECOND, '1970-01-01', '2025-01-01')
      AND from_ts <  DATEDIFF(SECOND, '1970-01-01', '2026-11-01')
)

SELECT
    Activity_Month,
    listen_count,
    Previous_Month_Listen_Count,

    listen_count - Previous_Month_Listen_Count AS MoM_Change,

    CAST(
        100.0 * (listen_count - Previous_Month_Listen_Count)
        / NULLIF(Previous_Month_Listen_Count, 0)
        AS DECIMAL(10, 2)
    ) AS MoM_Change_Percentage

FROM MonthlyActivity
ORDER BY from_ts;




--- Year-over-Year (YoY) Analysis ---
WITH MonthlyActivity AS (
    SELECT
        YEAR(DATEADD(SECOND, from_ts, '1970-01-01')) AS Activity_Year,
        MONTH(DATEADD(SECOND, from_ts, '1970-01-01')) AS Month_Number,
        DATENAME(MONTH, DATEADD(SECOND, from_ts, '1970-01-01')) AS Month_Name,
        listen_count

    FROM dbo.listening_activity

    WHERE from_ts >= DATEDIFF(SECOND, '1970-01-01', '2025-01-01')
      AND from_ts <  DATEDIFF(SECOND, '1970-01-01', '2026-11-01')
)

SELECT
    Current_Year.Month_Name,

    Previous_Year.listen_count AS Previous_Year_Listen_Count,
    Current_Year.listen_count AS Current_Year_Listen_Count,

    Current_Year.listen_count - Previous_Year.listen_count AS YoY_Change,

    CAST(
        100.0 * (
            Current_Year.listen_count - Previous_Year.listen_count
        ) / NULLIF(Previous_Year.listen_count, 0)
        AS DECIMAL(10, 2)
    ) AS YoY_Change_Percentage

FROM MonthlyActivity AS Current_Year

INNER JOIN MonthlyActivity AS Previous_Year
    ON Current_Year.Month_Number = Previous_Year.Month_Number
    AND Current_Year.Activity_Year = Previous_Year.Activity_Year + 1

WHERE Current_Year.Activity_Year = 2026
  AND Previous_Year.Activity_Year = 2025

ORDER BY Current_Year.Month_Number;