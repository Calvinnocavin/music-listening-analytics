
import pandas as pd
import json
from datetime import datetime, timezone, timedelta


# LOAD RAW DATA & API INFORMATION
INPUT_FILE = "listening_activity.json"
OUTPUT_FILE = "listening_activity_cleaned.csv"

MY_TIMEZONE = timezone(timedelta(hours=8))
with open(INPUT_FILE, "r", encoding="utf-8") as file:
    data = json.load(file)
metadata = data["metadata"]
activity = data["listening_activity"]
df = pd.DataFrame(activity)

# Keep the original API columns
columns = ["from_ts", "to_ts", "listen_count", "time_range"]
df = df[columns].copy()
def format_timestamp(timestamp):
    if timestamp is None:
        return "N/A"
    dt = datetime.fromtimestamp(
        timestamp,
        tz=timezone.utc
    )
    return dt.astimezone(MY_TIMEZONE).strftime(
        "%Y-%m-%d %H:%M:%S"
    )

print("LISTENING ACTIVITY DATA TRANSFORMATION")
print("\n========== API INFORMATION ==========")
print(f"Data Range: {metadata.get('range', 'N/A')}")
print(f"From: {format_timestamp(metadata.get('from_ts'))}")
print(f"To: {format_timestamp(metadata.get('to_ts'))}")
print(f"Last Updated: {format_timestamp(metadata.get('last_updated'))}")
print(f"Records Retrieved: {len(df)}")
print("\nOriginal API Columns:")
print(df.columns.tolist())
# December 2026 is incomplete based on extraction metadata
if metadata.get("to_ts"):
    print("\nNote: December 2026 is an incomplete month based on the extraction date.")



# DATA QUALITY CHECKS
print("\n========== DATA QUALITY CHECKS ==========")
print(f"\nTotal Records: {len(df)}")
print("\n--- MISSING VALUES ---")
missing_values = df.isnull().sum()
print(missing_values)
print("Total Missing Values:", missing_values.sum())
print("\n--- DUPLICATE CHECKS ---")
duplicate_rows = df.duplicated().sum()
duplicate_months = df["from_ts"].duplicated().sum()
print("Completely Duplicated Rows:", duplicate_rows)
print("Duplicate Monthly Records:", duplicate_months)
print("\n--- LISTEN COUNT SUMMARY ---")
print(df["listen_count"].describe())


# CLEANING, VALIDATION & EXPORT
print("\n========== CLEANING & VALIDATION ==========")
# Keep all monthly records.
# Sort records chronologically using the original timestamp.
cleaned_df = (
    df.sort_values("from_ts")
      .reset_index(drop=True)
      .copy()
)
print("\n--- VALIDATION RESULTS ---")
print("Original Records:", len(df))
print("Final Records:", len(cleaned_df))
print("Removed Records:", len(df) - len(cleaned_df))
print("Missing Values:", cleaned_df.isnull().sum().sum())
print("Duplicate Rows:", cleaned_df.duplicated().sum())
print(
    "Duplicate Monthly Records:",
    cleaned_df["from_ts"].duplicated().sum()
)
print(
    "Sorted Chronologically:",
    cleaned_df["from_ts"].is_monotonic_increasing
)
print("\n--- FINAL DATASET ---")
print("Columns:", cleaned_df.columns.tolist())
print("Total Records:", len(cleaned_df))

# Preview the first record
print("\n--- FIRST RECORD PREVIEW ---")
if not cleaned_df.empty:
    print(cleaned_df.iloc[0].to_string())
else:
    print("No records available.")

# Export cleaned dataset
cleaned_df.to_csv(
    OUTPUT_FILE,
    index=False,
    encoding="utf-8-sig"
)

print("\n========== EXPORT RESULTS ==========")
print("File Saved:", OUTPUT_FILE)
print("Total Records Exported:", len(cleaned_df))
print("\nTransformation completed successfully!")
