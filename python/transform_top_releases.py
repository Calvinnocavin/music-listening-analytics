    import json
    import pandas as pd

    # LOAD RAW DATA
    with open("top_releases_1000_year.json", "r", encoding="utf-8") as file:
        data = json.load(file)

    payload = data["payload"]
    releases = payload["releases"]

    columns = [
        "artist_mbids",
        "artist_name",
        "caa_id",
        "caa_release_mbid",
        "listen_count",
        "release_mbid",
        "release_name",
    ]
    df = pd.DataFrame(releases)[columns].copy()
    df["api_rank"] = range(1, len(df) + 1)


    # DATA QUALITY CHECKS
    print("\n========== DATA QUALITY CHECKS ==========")
    print(f"\nTotal records: {len(df)}")

    # DATA TYPES
    print("\n--- DATA TYPES ---")
    print(df.dtypes)

    # LISTEN COUNT SUMMARY
    print("\n--- LISTEN COUNT SUMMARY ---")
    print(df["listen_count"].describe())

    # MISSING VALUES
    print("\n--- MISSING VALUES ---")
    print(df.isnull().sum())

    # Missing Release MBID details
    missing_mbid_df = df[df["release_mbid"].isna()]
    print("\n--- MISSING RELEASE MBID DETAILS ---")
    print(missing_mbid_df[["api_rank", "release_name", "artist_name", "listen_count"]].to_string(index=False))


    # DUPLICATION CHECKS
    print("\n--- DUPLICATION CHECKS ---")
    # Duplicate Release MBID investigation
    valid_mbid_df = df[df["release_mbid"].notna()]
    dup_summary = (
        valid_mbid_df.groupby("release_mbid")
        .agg(
            record_count=("release_mbid", "size"),
            release_names=("release_name", "nunique"),
            artist_names=("artist_name", "nunique"),
            min_listen_count=("listen_count", "min"),
            max_listen_count=("listen_count", "max"),
        )
        .query("record_count > 1")
        .sort_values("record_count", ascending=False)
        .reset_index()
    )
    dup_mbids = dup_summary["release_mbid"].tolist()
    dup_rows = df[df["release_mbid"].isin(dup_mbids)]

    print("\n--- DUPLICATE RELEASE MBID SUMMARY ---")
    print(dup_summary.to_string(index=False))


    # UNIQUE ANALYSIS
    print("\n========== UNIQUE RELEASE ANALYSIS ==========")
    print("Total API records:", len(df))
    print("Unique Release MBIDs:", df["release_mbid"].nunique())
    print("Missing Release MBIDs:", df["release_mbid"].isna().sum())
    print("Duplicate Release MBID rows (valid MBID):", valid_mbid_df["release_mbid"].duplicated().sum())


    # CLEANING AND VALIDATION OUTPUT
    # DEDUPLICATE & PREPARE FINAL DATASET
    # Retain the record with the highest listen_count
    # for each valid Recording MBID.
    # Keep all records with missing Recording MBIDs.

    valid_deduped = valid_mbid_df.drop_duplicates(subset="release_mbid", keep="first")

    cleaned_df = (
        pd.concat([valid_deduped, missing_mbid_df], ignore_index=True)
        .sort_values("api_rank")
        .reset_index(drop=True)
    )

    print("\n========== CLEANING & VALIDATION ==========")
    print("Original records:", len(df))
    print("Cleaned records:", len(cleaned_df))
    print("Removed duplicate records:", len(df) - len(cleaned_df))
    print("Missing Release MBIDs:", cleaned_df["release_mbid"].isna().sum())
    print(
        "Remaining duplicate valid Release MBIDs:",
        cleaned_df.loc[cleaned_df["release_mbid"].notna(), "release_mbid"].duplicated().sum(),
    )


    # EXPORT REPORT
    output_file = "top_releases_1000_cleaned.csv"
    cleaned_df.to_csv(output_file, index=False, encoding="utf-8-sig")
    print("\n========== EXPORT COMPLETE ==========")
    print(f"File saved: {output_file}")
