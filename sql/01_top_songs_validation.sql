
USE music_listening_analytics;
GO


--------------------------------------------------
-- TOP SONGS
--------------------------------------------------


--------------------------------------------------
-- 1. DATA CORRECTION
--------------------------------------------------

-- 1.1 Update Missing Release Name

UPDATE dbo.top_songs

SET release_name = 'NORMAL (Korean ver.)'

WHERE cleaned_rank = 500
  AND recording_mbid = '714d9836-57a3-4974-ae17-048db59d89dd'
  AND release_name IS NULL;


-- 1.2 Verify Data Correction

SELECT
    cleaned_rank,
    track_name,
    artist_name,
    recording_mbid,
    release_mbid,
    release_name

FROM dbo.top_songs

WHERE cleaned_rank = 500;


--------------------------------------------------
-- 2. DATA VALIDATION
--------------------------------------------------

-- 2.1 Data Validation Summary

SELECT
    COUNT(*) AS Total_Records,

    SUM(CASE
        WHEN track_name IS NULL THEN 1 ELSE 0
    END) AS Missing_Track_Name,

    SUM(CASE
        WHEN artist_name IS NULL THEN 1 ELSE 0
    END) AS Missing_Artist_Name,

    SUM(CASE
        WHEN listen_count IS NULL THEN 1 ELSE 0
    END) AS Missing_Listen_Count,

    SUM(CASE
        WHEN recording_mbid IS NULL THEN 1 ELSE 0
    END) AS Missing_Recording_MBID,

    SUM(CASE
        WHEN release_name IS NULL THEN 1 ELSE 0
    END) AS Missing_Release_Name,

    COUNT(*) - COUNT(DISTINCT cleaned_rank)
        AS Duplicate_Cleaned_Rank,

    COUNT(*) - COUNT(DISTINCT api_rank)
        AS Duplicate_API_Rank,

    (
        SELECT COUNT(*)
        FROM dbo.top_songs
        WHERE recording_mbid IS NOT NULL
    ) -
    (
        SELECT COUNT(DISTINCT recording_mbid)
        FROM dbo.top_songs
        WHERE recording_mbid IS NOT NULL
    ) AS Duplicate_Recording_MBID_Rows

FROM dbo.top_songs;


-- 2.2 Missing Values for All Columns

SELECT
    SUM(CASE WHEN cleaned_rank IS NULL THEN 1 ELSE 0 END)
        AS Missing_Cleaned_Rank,

    SUM(CASE WHEN api_rank IS NULL THEN 1 ELSE 0 END)
        AS Missing_API_Rank,

    SUM(CASE WHEN track_name IS NULL THEN 1 ELSE 0 END)
        AS Missing_Track_Name,

    SUM(CASE WHEN artist_name IS NULL THEN 1 ELSE 0 END)
        AS Missing_Artist_Name,

    SUM(CASE WHEN listen_count IS NULL THEN 1 ELSE 0 END)
        AS Missing_Listen_Count,

    SUM(CASE WHEN release_name IS NULL THEN 1 ELSE 0 END)
        AS Missing_Release_Name,

    SUM(CASE WHEN recording_mbid IS NULL THEN 1 ELSE 0 END)
        AS Missing_Recording_MBID,

    SUM(CASE WHEN artist_mbids IS NULL THEN 1 ELSE 0 END)
        AS Missing_Artist_MBIDs,

    SUM(CASE WHEN release_mbid IS NULL THEN 1 ELSE 0 END)
        AS Missing_Release_MBID

FROM dbo.top_songs;


-- 2.3 Duplicate Recording MBID Groups

SELECT
    recording_mbid,
    COUNT(*) AS Record_Count

FROM dbo.top_songs

WHERE recording_mbid IS NOT NULL

GROUP BY recording_mbid

HAVING COUNT(*) > 1;


--------------------------------------------------
-- 3. SUMMARY
--------------------------------------------------

SELECT
    COUNT(*) AS Total_Songs,

    COUNT(DISTINCT recording_mbid)
        AS Unique_Recording_MBIDs,

    COUNT(DISTINCT track_name)
        AS Unique_Track_Names,

    COUNT(DISTINCT artist_name)
        AS Unique_Artists,

    SUM(CASE
        WHEN recording_mbid IS NULL THEN 1 ELSE 0
    END) AS Songs_Without_Recording_MBID,

    SUM(CASE
        WHEN release_mbid IS NULL THEN 1 ELSE 0
    END) AS Songs_Without_Release_MBID,

    MIN(listen_count) AS Lowest_Listen_Count,

    MAX(listen_count) AS Highest_Listen_Count,

    AVG(CAST(listen_count AS DECIMAL(18, 2)))
        AS Average_Listen_Count

FROM dbo.top_songs;


--------------------------------------------------
-- 4. DATA ANALYSIS
--------------------------------------------------

-- 4.1 Top 20 Most Listened Songs

SELECT TOP 20
    cleaned_rank,
    track_name,
    artist_name,
    listen_count,
    release_name

FROM dbo.top_songs

ORDER BY
    listen_count DESC,
    cleaned_rank ASC;