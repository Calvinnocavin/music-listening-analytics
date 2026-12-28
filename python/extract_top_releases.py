import json
import requests
from datetime import datetime, timezone, timedelta

# EXTRACT RECORDINGS FROM API
BASE_URL = "https://api.listenbrainz.org/1/stats/sitewide/releases"
PARAMS = {
    "range": "all_time",
    "count": 1000,
    "offset": 0,
    "from_ts": 1735689600,
    "to_ts": 1792893875
}
OUTPUT_FILE = "top_releases_1000_year.json"

response = requests.get(BASE_URL, params=PARAMS, timeout=30)
response.raise_for_status()

data = response.json()
payload = data.get("payload", data)
releases = payload.get("releases", [])

# API EXTRACTION RESULTS
MY_TZ = timezone(timedelta(hours=8))

print("\n========== API EXTRACTION RESULTS ==========")
print("API request successful!")
print("Number of releases:", len(releases))
print("Range:", payload.get("range"))

# Check requested vs actual time range
print("\n========== TIME RANGE VALIDATION ==========")

for label, timestamp in [
    ("Requested From", PARAMS.get("from_ts")),
    ("Requested To", PARAMS.get("to_ts")),
    ("Actual From", payload.get("from_ts")),
    ("Actual To", payload.get("to_ts"))
]:
    if timestamp is not None:
        date = datetime.fromtimestamp(timestamp, MY_TZ)
        print(f"{label}: {timestamp} ({date})")
    else:
        print(f"{label}: Not available")

# Display API timestamps in original and readable formats
for field in ["last_updated", "from_ts", "to_ts"]:
    timestamp = payload.get(field)

    if timestamp is not None:
        date = datetime.fromtimestamp(timestamp, MY_TZ)
        print(f"{field.replace('_', ' ').title()}: {timestamp} ({date})")
    else:
        print(f"{field.replace('_', ' ').title()}: Not available")

# JSON STRUCTURE CHECK
print("\n========== JSON STRUCTURE CHECK ==========")
print("Total records:", len(releases))
print("Available payload keys:", list(payload.keys()))
if releases:
    print("\nAvailable keys:", list(releases[0].keys()))
    print("\nFirst release record:")
    print(json.dumps(releases[0], indent=4, ensure_ascii=False))
else:
    print("Warning: No release records returned.")

# SAVE RAW JSON & CHECK STRUCTURE
with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
    json.dump(data, file, ensure_ascii=False, indent=4)

print("\n========== FINAL EXPORT ==========")
print("Data saved successfully!")
print("Output file:", OUTPUT_FILE)


