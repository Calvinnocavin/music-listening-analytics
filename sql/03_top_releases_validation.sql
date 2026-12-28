
USE music_listening_analytics;
GO

--------------------------------------------------
-- TOP RELEASES
--------------------------------------------------

--------------------------------------------------
-- 1. DATA VALIDATION
--------------------------------------------------

-- 1.1 Missing Values

SELECT
    COUNT(*) AS Total_Records,

    SUM(CASE WHEN artist_mbids IS NULL THEN 1 ELSE 0 END)
        AS Missing_Artist_MBIDs,

    SUM(CASE WHEN artist_name IS NULL THEN 1 ELSE 0 END)
        AS Missing_Artist_Names,

    SUM(CASE WHEN caa_id IS NULL THEN 1 ELSE 0 END)
        AS Missing_CAA_IDs,

    SUM(CASE WHEN caa_release_mbid IS NULL THEN 1 ELSE 0 END)
        AS Missing_CAA_Release_MBIDs,

    SUM(CASE WHEN listen_count IS NULL THEN 1 ELSE 0 END)
        AS Missing_Listen_Counts,

    SUM(CASE WHEN release_mbid IS NULL THEN 1 ELSE 0 END)
        AS Missing_Release_MBIDs,

    SUM(CASE WHEN release_name IS NULL THEN 1 ELSE 0 END)
        AS Missing_Release_Names

FROM dbo.top_releases;


-- 1.2 Duplicate Release MBIDs

SELECT
    COUNT(*) - COUNT(DISTINCT release_mbid)
        AS Duplicate_Release_MBID_Rows

FROM dbo.top_releases
WHERE release_mbid IS NOT NULL;


--------------------------------------------------
-- 2. SUMMARY
--------------------------------------------------

SELECT
    COUNT(*) AS Total_Releases,

    COUNT(DISTINCT release_mbid)
        AS Unique_Release_MBIDs,

    COUNT(DISTINCT release_name)
        AS Unique_Release_Names,

    COUNT(DISTINCT artist_name)
        AS Unique_Artists,

    SUM(CASE
        WHEN release_mbid IS NULL THEN 1 ELSE 0
    END) AS Releases_Without_MBID,

    MIN(listen_count) AS Lowest_Listen_Count,

    MAX(listen_count) AS Highest_Listen_Count,

    AVG(CAST(listen_count AS DECIMAL(18, 2)))
        AS Average_Listen_Count

FROM dbo.top_releases;


--------------------------------------------------
-- 3. DATA ANALYSIS
--------------------------------------------------

-- 3.1 Top 20 Most Listened Releases

SELECT TOP 20
    release_name,
    artist_name,
    listen_count,
    release_mbid

FROM dbo.top_releases

ORDER BY
    listen_count DESC;
