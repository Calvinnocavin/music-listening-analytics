import json
import pandas as pd

# LOAD RAW DATA
with open("top_songs_1000_year.json", "r", encoding="utf-8") as file:
    data = json.load(file)

payload = data["payload"]
recordings = payload["recordings"]

columns = [
    "track_name",
    "artist_name",
    "listen_count",
    "release_name",
    "recording_mbid",
    "artist_mbids",
    "release_mbid",
]

df = pd.DataFrame(recordings)[columns].copy()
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


# Missing Recording MBID Details
missing_mbid_df = df[df["recording_mbid"].isna()]
print("\n--- MISSING RECORDING MBID DETAILS ---")
print(missing_mbid_df[["api_rank", "track_name", "artist_name", "listen_count"]].to_string(index=False))


# DUPLICATION CHECKS
print("\n--- DUPLICATION CHECKS ---")

# Completely duplicated rows
df_hashable = df.copy()
df_hashable["artist_mbids"] = df_hashable["artist_mbids"].apply(
    lambda x: tuple(x) if isinstance(x, list) else x
)

duplicate_rows = df_hashable[
    df_hashable.duplicated(keep=False)
]

print("Completely duplicated rows:", df_hashable.duplicated().sum())

if not duplicate_rows.empty:
    print("\n--- COMPLETELY DUPLICATED ROW DETAILS ---")
    print(
        df.loc[duplicate_rows.index].to_string(index=False)
    )


# Duplicate Recording MBIDs (exclude missing MBIDs)
valid_mbid_df = df[df["recording_mbid"].notna()].copy()

dup_mbid_df = valid_mbid_df[
    valid_mbid_df.duplicated(
        subset=["recording_mbid"],
        keep=False
    )
]

print(
    "Duplicate valid Recording MBID rows:",
    valid_mbid_df["recording_mbid"].duplicated().sum()
)

if not dup_mbid_df.empty:

    # Duplicate Recording MBID Summary
    dup_summary = (
        dup_mbid_df.groupby("recording_mbid")
        .agg(
            record_count=("recording_mbid", "size"),
            track_names=("track_name", "nunique"),
            artist_names=("artist_name", "nunique"),
            release_count=("release_mbid", "nunique"),
            min_listen_count=("listen_count", "min"),
            max_listen_count=("listen_count", "max"),
        )
        .sort_values("record_count", ascending=False)
        .reset_index()
    )

    print("\n--- DUPLICATE RECORDING MBID SUMMARY ---")
    print(dup_summary.to_string(index=False))

# UNIQUE & DISTINCT ANALYSIS
print("\n========== UNIQUE & DISTINCT ANALYSIS ==========")

print("Total records:", len(df))

print(
    "Unique Recording MBIDs (excluding missing):",
    df["recording_mbid"].nunique()
)

print(
    "Missing Recording MBIDs:",
    df["recording_mbid"].isna().sum()
)

print(
    "Unique Track + Artist combinations:",
    len(df.drop_duplicates(subset=["track_name", "artist_name"]))
)

print(
    "Distinct complete records:",
    len(df_hashable.drop_duplicates())
)


# DEDUPLICATE & PREPARE FINAL DATASET
# Retain the record with the highest listen_count
# for each valid Recording MBID.
# Keep all records with missing Recording MBIDs.

df_with_id = valid_mbid_df.loc[
    valid_mbid_df.groupby("recording_mbid")["listen_count"].idxmax()
].copy()

df_cleaned = (
    pd.concat([df_with_id, missing_mbid_df], ignore_index=True)
    .sort_values("api_rank")
    .reset_index(drop=True)
)

# Generate new ranking while preserving original API rank
df_cleaned.insert(0, "cleaned_rank", range(1, len(df_cleaned) + 1))


# CLEANING VALIDATION
print("\n========== CLEANING VALIDATION ==========")

print("Original records:", len(df))
print("Final records:", len(df_cleaned))
print("Removed duplicate records:", len(df) - len(df_cleaned))

print(
    "Records without Recording MBID:",
    df_cleaned["recording_mbid"].isna().sum()
)

print(
    "Remaining duplicate valid Recording MBIDs:",
    df_cleaned["recording_mbid"].dropna().duplicated().sum()
)

cleaned_hashable = df_cleaned.copy()
cleaned_hashable["artist_mbids"] = cleaned_hashable["artist_mbids"].apply(
    lambda x: tuple(x) if isinstance(x, list) else x
)

print(
    "Distinct complete records:",
    len(cleaned_hashable.drop_duplicates())
)


# FINAL REPORT & EXPORT
OUTPUT_FILE = "top_songs_1000_cleaned.csv"

df_cleaned.to_csv(
    OUTPUT_FILE,
    index=False,
    encoding="utf-8-sig"
)

print("\n========== FINAL REPORT ==========")
print("Data cleaning completed successfully!")
print("Original records:", len(df))
print("Final records:", len(df_cleaned))
print("Removed duplicate records:", len(df) - len(df_cleaned))
print(
    "Records retained:",
    len(df_cleaned) == len(df) - dup_mbid_df["recording_mbid"].nunique()
    if not dup_mbid_df.empty
    else len(df_cleaned) == len(df)
)
print("Final dataset:", OUTPUT_FILE)
print("Export completed successfully!")
