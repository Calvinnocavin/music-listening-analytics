
USE music_listening_analytics;
GO

--------------------------------------------------
-- TOP ARTISTS
--------------------------------------------------

--------------------------------------------------
-- 1. DATA VALIDATION
--------------------------------------------------

-- 1.1 Missing Values

SELECT
    COUNT(*) AS Total_Records,

    SUM(CASE WHEN artist_mbid IS NULL THEN 1 ELSE 0 END)
        AS Missing_Artist_MBIDs,

    SUM(CASE WHEN artist_name IS NULL THEN 1 ELSE 0 END)
        AS Missing_Artist_Names,

    SUM(CASE WHEN listen_count IS NULL THEN 1 ELSE 0 END)
        AS Missing_Listen_Counts,

    SUM(CASE WHEN api_rank IS NULL THEN 1 ELSE 0 END)
        AS Missing_API_Ranks

FROM dbo.top_artists;


-- 1.2 Duplicate Artist MBIDs

SELECT
    COUNT(*) - COUNT(DISTINCT artist_mbid)
        AS Duplicate_Artist_MBID_Rows

FROM dbo.top_artists
WHERE artist_mbid IS NOT NULL;


--------------------------------------------------
-- 2. SUMMARY
--------------------------------------------------

SELECT
    COUNT(*) AS Total_Artists,

    COUNT(DISTINCT artist_mbid)
        AS Unique_Artist_MBIDs,

    COUNT(DISTINCT artist_name)
        AS Unique_Artist_Names,

    SUM(CASE
        WHEN artist_mbid IS NULL THEN 1 ELSE 0
    END) AS Artists_Without_MBID,

    MIN(listen_count) AS Lowest_Listen_Count,

    MAX(listen_count) AS Highest_Listen_Count,

    AVG(CAST(listen_count AS DECIMAL(18, 2)))
        AS Average_Listen_Count

FROM dbo.top_artists;


--------------------------------------------------
-- 3. DATA ANALYSIS
--------------------------------------------------

-- 3.1 Top 20 Most Listened Artists

SELECT TOP 20
    api_rank,
    artist_name,
    listen_count,
    artist_mbid

FROM dbo.top_artists

ORDER BY
    listen_count DESC,
    api_rank ASC;
