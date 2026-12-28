import json
import pandas as pd

# LOAD RAW DATA
with open("top_artists_1000_year.json", "r", encoding="utf-8") as file:
    data = json.load(file)

payload = data["payload"]
artists = payload["artists"]

df = pd.DataFrame(artists)[
    ["artist_mbid", "artist_name", "listen_count"]
].copy()

df["api_rank"] = range(1, len(df) + 1)


# DATA QUALITY CHECKS
print("\n========== DATA QUALITY CHECKS ==========")
print("Total records:", len(df))

# DATA TYPES
print("\n--- DATA TYPES ---")
print(df.dtypes)

# LISTEN COUNT SUMMARY
print("\n--- LISTEN COUNT SUMMARY ---")
print(df["listen_count"].describe())

# MISSING VALUES
print("\n--- MISSING VALUES ---")
print(df.isnull().sum())
# Missing Artist MBID Details
missing_mbid_df = df[df["artist_mbid"].isna()]

if not missing_mbid_df.empty:
    print("\n--- MISSING ARTIST MBID DETAILS ---")
    print(
        missing_mbid_df[
            ["api_rank", "artist_name", "listen_count"]
        ].to_string(index=False)
    )

# DUPLICATION CHECKS
print("\n--- DUPLICATION CHECKS ---")

# Completely duplicated rows
duplicate_rows = df[df.duplicated(keep=False)]

print("Completely duplicated rows:", df.duplicated().sum())

if not duplicate_rows.empty:
    print("\n--- COMPLETELY DUPLICATED ROW DETAILS ---")
    print(
        duplicate_rows.sort_values("api_rank").to_string(index=False)
    )


# Duplicate Artist MBIDs (exclude missing MBIDs)
valid_mbid_df = df[df["artist_mbid"].notna()]

dup_mbid_df = valid_mbid_df[
    valid_mbid_df.duplicated(subset=["artist_mbid"], keep=False)
]

print(
    "Duplicate valid Artist MBID rows:",
    valid_mbid_df["artist_mbid"].duplicated().sum()
)

if not dup_mbid_df.empty:
    print("\n--- DUPLICATE ARTIST MBID DETAILS ---")
    print(
        dup_mbid_df[
            ["api_rank", "artist_name", "artist_mbid", "listen_count"]
        ]
        .sort_values(["artist_mbid", "api_rank"])
        .to_string(index=False)
    )

# Duplicate Artist Names
dup_name_df = df[
    df.duplicated(subset=["artist_name"], keep=False)
]

print(
    "Duplicate Artist Name rows:",
    df["artist_name"].duplicated().sum()
)

if not dup_name_df.empty:
    print("\n--- DUPLICATE ARTIST NAME DETAILS ---")
    print(
        dup_name_df[
            ["api_rank", "artist_name", "artist_mbid", "listen_count"]
        ]
        .sort_values(["artist_name", "api_rank"])
        .to_string(index=False)
    )

# UNIQUE & DISTINCT ANALYSIS
print("\n========== UNIQUE & DISTINCT ANALYSIS ==========")

print("Total records:", len(df))

print(
    "Unique Artist MBIDs (excluding missing):",
    df["artist_mbid"].nunique()
)

print(
    "Missing Artist MBIDs:",
    df["artist_mbid"].isna().sum()
)

print(
    "Unique Artist Names (excluding missing):",
    df["artist_name"].nunique()
)

print(
    "Distinct complete records:",
    len(df.drop_duplicates())
)

# PREPARE & EXPORT FINAL DATASET
df_cleaned = df.copy()
# CLEANING VALIDATION
print("\n========== CLEANING VALIDATION ==========")

print("Original records:", len(df))
print("Final records:", len(df_cleaned))

print(
    "Records without Artist MBID:",
    df_cleaned["artist_mbid"].isna().sum()
)

print(
    "Remaining duplicate valid Artist MBIDs:",
    df_cleaned["artist_mbid"].dropna().duplicated().sum()
)

print(
    "Remaining duplicate Artist Names:",
    df_cleaned["artist_name"].duplicated().sum()
)

print(
    "Distinct complete records:",
    len(df_cleaned.drop_duplicates())
)

# FINAL REPORT & EXPORT
OUTPUT_FILE = "top_artists_1000_cleaned.csv"

df_cleaned.to_csv(
    OUTPUT_FILE,
    index=False,
    encoding="utf-8-sig"
)

print("\n========== FINAL REPORT ==========")
print("Data cleaning completed successfully!")
print("Original records:", len(df))
print("Final records:", len(df_cleaned))
print("Records retained:", len(df_cleaned) == len(df))
print("Final dataset:", OUTPUT_FILE)
print("Export completed successfully!")
