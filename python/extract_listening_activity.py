
import json
from datetime import datetime, timezone, timedelta

import pandas as pd
import requests


# API CONFIGURATION
BASE_URL = "https://api.listenbrainz.org/1/stats/sitewide/listening-activity"
PARAMS = {"range": "this_year"}
OUTPUT_FILE = "listening_activity.json"

MY_TIMEZONE = timezone(timedelta(hours=8))
# TIMESTAMP FUNCTIONS
def format_timestamp(timestamp):
    if timestamp is None:
        return "N/A"
    dt = datetime.fromtimestamp(timestamp, tz=timezone.utc)
    return dt.astimezone(MY_TIMEZONE).isoformat(sep=" ")
def display_timestamp(label, timestamp):
    if timestamp is None:
        print(f"{label}: N/A")
    else:
        print(f"{label}: {timestamp} ({format_timestamp(timestamp)})")


# EXTRACT DATA FROM API
response = requests.get(
    BASE_URL,
    params=PARAMS,
    timeout=30
)
response.raise_for_status()
payload = response.json().get("payload", {})
activity = payload.get("listening_activity", [])
print("=" * 50)
print("LISTENING ACTIVITY EXTRACTION")
print("=" * 50)
print(f"Requested Range: {PARAMS['range']}")
print(f"Number of activity records: {len(activity)}")


# API METADATA
print("\n========== API METADATA ==========")
print(f"Range: {payload.get('range', 'N/A')}")
display_timestamp("Actual From", payload.get("from_ts"))
display_timestamp("Actual To", payload.get("to_ts"))
display_timestamp("Last Updated", payload.get("last_updated"))
display_timestamp("From Ts", payload.get("from_ts"))
display_timestamp("To Ts", payload.get("to_ts"))


# DATA INSPECTION
df = pd.DataFrame(activity)
print("\n========== DATA QUALITY CHECKS ==========")
print(f"Total records: {len(df)}")
print("\n--- DATA TYPES ---")
print(df.dtypes)
print("\n--- MISSING VALUES ---")
print(df.isnull().sum())
print("\n--- ACTIVITY FIELDS ---")
print(df.columns.tolist())


# FIRST RECORD PREVIEW
print("\n========== FIRST ACTIVITY RECORD ==========")
if not df.empty:
    print(json.dumps(
        df.iloc[0].to_dict(),
        indent=4,
        ensure_ascii=False
    ))
else:
    print("No activity records returned.")


# EXPORT JSON
output_data = {
    "metadata": {
        "range": payload.get("range"),
        "from_ts": payload.get("from_ts"),
        "to_ts": payload.get("to_ts"),
        "last_updated": payload.get("last_updated"),
        "record_count": len(activity),
        "extracted_at": datetime.now(timezone.utc).isoformat()
    },
    "listening_activity": activity
}

with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
    json.dump(
        output_data,
        file,
        indent=4,
        ensure_ascii=False
    )


# FINAL SUMMARY
print("\n========== EXTRACTION SUMMARY ==========")
print(f"Total records extracted: {len(activity)}")
print(f"Range: {payload.get('range')}")
print(f"Final dataset: {OUTPUT_FILE}")
print("\nExtraction completed successfully!")
