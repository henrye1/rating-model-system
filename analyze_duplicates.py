#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Analyze duplicate records in detail
"""
import pandas as pd
import sys
import io

# Set UTF-8 encoding for Windows console
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

results_file = "output/runs/run_20260113_085514/02_baseline_results.csv"

print("=" * 70)
print("DETAILED DUPLICATE ANALYSIS")
print("=" * 70)
print()

df = pd.read_csv(results_file)

print(f"Total records in file: {len(df)}")
print()

# Check for duplicates based on MoodysID + RptDate
duplicates_mask = df.duplicated(subset=['MoodysID', 'RptDate'], keep=False)
num_duplicates = duplicates_mask.sum()

print(f"Records involved in duplicates: {num_duplicates}")
print(f"Unique records (no duplicates): {len(df) - num_duplicates}")
print()

if num_duplicates > 0:
    dup_df = df[duplicates_mask].sort_values(['MoodysID', 'RptDate'])

    # Count number of duplicate groups
    dup_groups = dup_df.groupby(['MoodysID', 'RptDate']).size()
    num_groups = len(dup_groups)

    print(f"Number of duplicate groups: {num_groups}")
    print(f"Average records per duplicate group: {num_duplicates / num_groups:.2f}")
    print()

    # Show distribution of duplicate group sizes
    print("DUPLICATE GROUP SIZE DISTRIBUTION:")
    print("-" * 50)
    group_size_dist = dup_groups.value_counts().sort_index()
    for size, count in group_size_dist.items():
        print(f"  {size} duplicate records: {count} groups ({count * size} total records)")
    print()

    # Show some example duplicates
    print("EXAMPLE DUPLICATE RECORDS:")
    print("-" * 50)

    # Get first few duplicate groups
    unique_dup_keys = dup_df[['MoodysID', 'RptDate']].drop_duplicates().head(5)

    for idx, row in unique_dup_keys.iterrows():
        moody_id = row['MoodysID']
        rpt_date = row['RptDate']

        subset = df[(df['MoodysID'] == moody_id) & (df['RptDate'] == rpt_date)]

        print(f"\nMoodysID: {moody_id}, RptDate: {rpt_date}")
        print(f"Company: {subset.iloc[0]['Moodys_Legal_Name']}")
        print(f"Number of duplicates: {len(subset)}")

        # Check if values are identical or different
        cols_to_check = ['Client Rating', 'SP_Corporate', 'BusinessRiskAssessment',
                        'FinancialRiskAssessment', 'CPG']

        print("\nKey fields:")
        for col in cols_to_check:
            if col in subset.columns:
                values = subset[col].unique()
                if len(values) == 1:
                    print(f"  {col}: {values[0]} (SAME)")
                else:
                    print(f"  {col}: {list(values)} (DIFFERENT)")

    print()
    print("=" * 70)
    print("RECOMMENDATIONS")
    print("=" * 70)
    print()
    print("You have 790 duplicate records in your input data.")
    print()
    print("Possible causes:")
    print("  1. Multiple time periods for same company")
    print("  2. Data extraction issue creating duplicate rows")
    print("  3. Same company with different ratings (provisional vs final)")
    print()
    print("If the ~8,500 count seems too high, you should:")
    print("  1. Check your source data for duplicates")
    print("  2. Decide which records to keep (latest date, final rating, etc.)")
    print("  3. Deduplicate before running the model")
    print()
    print(f"After deduplication, you would have: ~{len(df) - num_duplicates + num_groups} unique records")
    print()

else:
    print("No duplicates found!")
