# Music Listening Analytics

Hello. This is an end-to-end data analytics project using public listening statistics from ListenBrainz. This project explores music listening patterns and popularity using Python, SQL Server and SSMS.

## 1. Project Overview

This project uses data from the ListenBrainz Public API to explore listening patterns and music popularity on the platform.

The analysis focuses on two areas:

- **All-time Music Rankings:** Top 1,000 songs, artists and releases based on ListenBrainz all-time statistics.
- **Listening Activity Trends:** Monthly listening activity and year-over-year patterns across the platform, focusing on January 2025 to October 2026.

The objective is to transform raw API data into structured datasets, store and validate the data in a relational database and perform SQL-based analysis to identify meaningful insights.

## 2. Project Objectives

- Retrieve music statistics using the ListenBrainz Public API.
- Extract and transform JSON data using Python.
- Clean and validate datasets using Pandas.
- Store structured datasets in SQL Server.
- Perform data validation and analytical queries using SQL.
- Explore music rankings and listening activity trends.
- Identify meaningful patterns and changes in platform-level listening activity.

## 3. Data Source & Scope

**Data Source:** ListenBrainz

The project uses publicly available sitewide listening statistics from ListenBrainz.

| Dataset            | Data Coverage       | Extracted Records | Final Cleaned Records |
| ------------------ | ------------------- | ----------------: | --------------------: |
| Top Songs          | All-time            |             1,000 |                   984 |
| Top Artists        | All-time            |             1,000 |                 1,000 |
| Top Releases       | All-time            |             1,000 |                   997 |
| Listening Activity | Jan 2025 – Dec 2026 |                24 |                    24 |
| **Total**          |                     |         **3,024** |             **3,005** |

**Important:** The music rankings represent all-time statistics provided by ListenBrainz and are not limited to 2025 and 2026. Although the Listening Activity dataset contains 24 monthly records, the main analysis focuses on January 2025 to October 2026, covering 22 complete months. November and December 2026 are excluded from the main analysis.

## 4. Python Data Preparation & Cleaning

Python and Pandas were used to extract, inspect, clean and transform the API responses into CSV datasets.

### 4.1 Top Songs

- Retrieved the top 1,000 all-time recordings.
- Checked missing values and duplicate Recording MBIDs.
- Removed 16 excess duplicate records based on Recording MBID.
- Retained the record with the highest Listen Count for each duplicated Recording MBID.
- Retained records with missing Recording MBIDs.
- Left the missing Release MBID unchanged because the correct release identifier could not be reliably established.

### 4.2 Top Artists

- Retrieved the top 1,000 all-time artists.
- Checked missing values and duplicate Artist MBIDs.
- Retained all records, including 8 records with missing Artist MBIDs.
- Retained repeated artist names rather than merging records without sufficient evidence that they represent the same entity.

### 4.3 Top Releases

- Retrieved the top 1,000 all-time releases.
- Checked missing values and duplicate Release MBIDs.
- Removed 3 excess duplicate records based on Release MBID.
- Retained the record with the highest Listen Count for each duplicated Release MBID.
- Retained 8 records with missing Release MBIDs.

### 4.4 Listening Activity

- Retrieved monthly listening activity from the ListenBrainz API.
- Converted Unix timestamps into date values.
- Prepared the monthly records for the selected analysis period.
- Checked missing values, duplicate monthly records and chronological order.
- Retained the extracted monthly records in the output dataset.

## 5. Data Cleaning Assumptions

The following assumptions were applied during Python data cleaning:

- **Top Songs:** For duplicate Recording MBIDs, retain only the record with the highest Listen Count. Missing Recording MBIDs are retained.
- **Top Artists:** Retain all records, including repeated artist names and records with missing Artist MBIDs.
- **Top Releases:** For duplicate Release MBIDs, retain only the record with the highest Listen Count. Missing Release MBIDs are retained.
- **Missing Identifiers:** Do not assign or infer missing MBIDs based only on matching names, as different versions, editions or entities may exist.
- **Missing Release Name:** Correct the missing value only when it can be reliably confirmed using the associated Recording MBID.

These assumptions help preserve the available data without making unsupported identity matches or combining listening counts whose additivity cannot be confirmed.

## 6. SQL Database Development & Analysis

Microsoft SQL Server was used to store the Python-cleaned CSV datasets in a relational database and perform further data validation and analysis.

### 6.1 Database Setup

- **Database:** music_listening_analytics
- **Database Engine:** Microsoft SQL Server 2025 Developer Edition
- **SQL Environment:** SQL Server Management Studio (SSMS) 22

### 6.2 Database Tables

The four Python-cleaned CSV datasets were imported into SQL Server as individual tables.

| SQL Table              | Source Dataset     | Imported Records |
| ---------------------- | ------------------ | ---------------: |
| dbo.top_songs          | Top Songs          |              984 |
| dbo.top_artists        | Top Artists        |            1,000 |
| dbo.top_releases       | Top Releases       |              997 |
| dbo.listening_activity | Listening Activity |               24 |
| **Total**              |                    |        **3,005** |

### 6.3 SQL Data Validation

SQL queries were developed to validate the imported tables and check data consistency.

The validation process includes:

- Checking total record counts.
- Identifying missing values separately for each column.
- Checking duplicate identifiers based on the relevant MBID column while excluding NULL values.
- Verifying that the imported records are consistent with the Python-cleaned datasets.

The validation checks cover the following fields:

| Dataset            | Missing Value Checks                        | Duplicate Identifier Check |
| ------------------ | ------------------------------------------- | -------------------------- |
| Top Songs          | All 9 columns                               | Recording MBID             |
| Top Artists        | All 4 columns                               | Artist MBID                |
| Top Releases       | All 7 columns                               | Release MBID               |
| Listening Activity | Relevant date and listening activity fields | Monthly records            |

### 6.4 SQL Data Summary

Summary queries were developed to provide an overview of each dataset.

The summaries include:

- Total number of records.
- Number of unique songs, artists and releases based on their respective identifiers and names.
- Records with missing MBIDs.
- Lowest and highest Listen Count.
- Average Listen Count.

### 6.5 SQL Data Analysis

SQL analytical queries were developed to explore music rankings and monthly listening activity.

The analysis includes:

- Identifying the Top 20 most listened songs.
- Identifying the Top 20 most listened artists.
- Identifying the Top 20 most listened releases.
- Reviewing monthly listening activity from January 2025 to October 2026.
- Comparing monthly activity between 2025 and 2026.
- Analysing month-over-month (MoM) changes.
- Comparing year-over-year (YoY) listening activity for corresponding months.

**Key Findings:**

- **Top Song:** "SWIM" by BTS, with 579,670 listens.
- **Top Artist:** Radiohead, with 3,654,336 listens.
- **Top Release:** "OK Computer" by Radiohead, with 1,365,192 listens.
- **Highest Monthly Listening Activity (2026):** October with 62,003,621 listens.
- **Lowest Monthly Listening Activity (2026):** February with 42,650,353 listens.
- **Highest Monthly Listening Activity (2025):** December with 41,998,762 listens.
- **Lowest Monthly Listening Activity (2025):** February with 32,162,669 listens.

**Month-over-Month (MoM) Findings:**

- The largest monthly increase occurred in October 2026, with listening activity rising by **29.19%** compared with September 2026.
- The largest monthly decrease occurred in February 2025, with listening activity declining by **7.11%** compared with January 2025.

**Year-over-Year (YoY) Findings:**

- All 10 comparable months from January to October 2026 recorded higher listening activity than their corresponding months in 2025.
- The highest YoY increase occurred in October, at **52.43%**.
- The lowest YoY increase occurred in September, at **26.68%**.

The analysis describes changes in platform-level listening activity and does not establish the reasons behind those changes.
