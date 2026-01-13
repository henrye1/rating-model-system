#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Debug the Total Count = 9503 issue in Detailed Ratio Analysis
"""
import pandas as pd
import sys
import io

# Set UTF-8 encoding for Windows console
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

print("=" * 80)
print("DEBUGGING TOTAL COUNT = 9503")
print("=" * 80)
print()

# Load the data
results_file = "output/runs/run_20260113_093526/02_baseline_results.csv"

df = pd.read_csv(results_file)
print(f"Total records in file: {len(df):,}")
print()

# Check for duplicates
duplicates = df.duplicated(subset=['MoodysID', 'RptDate'], keep=False).sum()
print(f"Duplicate records: {duplicates}")
print(f"Unique records: {len(df) - duplicates}")
print()

# Check Client Rating distribution
print("CLIENT RATING DISTRIBUTION:")
print("-" * 80)
client_rating_dist = df['Client Rating'].value_counts()
print(f"Total with Client Rating: {client_rating_dist.sum()}")
print(f"Number of unique ratings: {len(client_rating_dist)}")
print()

# Map Client Ratings to ordinal for analysis (simulating what the app does)
RATING_TO_NUM = {
    "Aaa": 0.5, "Aa1": 1.0, "Aa2": 1.5, "Aa3": 2.0,
    "A1": 2.5, "A2": 3.0, "A3": 3.5,
    "Baa1": 4.0, "Baa2": 4.5, "Baa3": 5.0,
    "Ba1": 5.5, "Ba2": 6.0, "Ba3": 6.5,
    "B1": 7.0, "B2": 7.5, "B3": 8.0,
    "Caa1": 8.5, "Caa2": 9.0, "Caa3": 9.5,
    "Ca": 10.0, "C": 10.0,
    # Provisional ratings
    "(P)Aaa": 0.5, "(P)Aa1": 1.0, "(P)Aa2": 1.5, "(P)Aa3": 2.0,
    "(P)A1": 2.5, "(P)A2": 3.0, "(P)A3": 3.5,
    "(P)Baa1": 4.0, "(P)Baa2": 4.5, "(P)Baa3": 5.0,
    "(P)Ba1": 5.5, "(P)Ba2": 6.0, "(P)Ba3": 6.5,
    "(P)B1": 7.0, "(P)B2": 7.5, "(P)B3": 8.0,
    "(P)Caa1": 8.5, "(P)Caa2": 9.0, "(P)Caa3": 9.5,
    "(P)Ca": 10.0, "(P)C": 10.0,
}

df['Ordinal_Rating'] = df['Client Rating'].map(RATING_TO_NUM)

print("RECORDS BY ORDINAL RATING:")
print("-" * 80)
ordinal_dist = df['Ordinal_Rating'].value_counts().sort_index()
print(ordinal_dist.to_string())
print()
print(f"Total records with ordinal mapping: {ordinal_dist.sum()}")
print()

# Now check the Return on Capital Ratio specifically (the one in the screenshot)
ratio_col = 'Return on Capital (%)'

if ratio_col in df.columns:
    print(f"ANALYZING: {ratio_col}")
    print("-" * 80)

    # Group by rating categories (like the app does)
    RATING_CATEGORIES = ['AAA', 'AA+', 'AA', 'AA-', 'A+', 'A', 'A-', 'BBB+', 'BBB', 'BBB-',
                         'BB+', 'BB', 'BB-', 'B+', 'B', 'B-', 'CCC+', 'CCC', '<CCC']

    SP_RATING_TO_ORDINAL = {
        'AAA': 0.5, 'AA+': 1.0, 'AA': 1.5, 'AA-': 2.0,
        'A+': 2.5, 'A': 3.0, 'A-': 3.5,
        'BBB+': 4.0, 'BBB': 4.5, 'BBB-': 5.0,
        'BB+': 5.5, 'BB': 6.0, 'BB-': 6.5,
        'B+': 7.0, 'B': 7.5, 'B-': 8.0,
        'CCC+': 8.5, 'CCC': 9.0, '<CCC': 9.5
    }

    counts_by_rating = {}
    total_count = 0

    for rating in RATING_CATEGORIES:
        ordinal = SP_RATING_TO_ORDINAL.get(rating, 5.0)
        mask = df['Ordinal_Rating'] == ordinal
        subset = df.loc[mask, ratio_col].dropna()

        count = len(subset)
        counts_by_rating[rating] = count
        total_count += count

        if count > 0:
            print(f"{rating:8s}: {count:5d} records")

    print()
    print(f"{'TOTAL':8s}: {total_count:5d} records")
    print()

    if total_count > len(df):
        print(f"❌ PROBLEM: Total count ({total_count}) > Total records ({len(df)})")
        print()
        print("This means records are being counted multiple times!")
        print()

        # Check for the discrepancy
        diff = total_count - len(df)
        print(f"Difference: {diff} extra counts")
        print()

        # This could happen if:
        print("Possible causes:")
        print("1. Some records have the same ordinal value (e.g., (P)A1 and A1 both map to 2.5)")
        print("2. Multiple Moody's ratings map to the same S&P rating category")
        print("3. Data processing issue creating phantom records")
        print()

        # Check for ordinal collisions
        print("CHECKING FOR ORDINAL COLLISIONS:")
        print("-" * 80)
        ordinal_to_ratings = {}
        for rating, ordinal in RATING_TO_NUM.items():
            if ordinal not in ordinal_to_ratings:
                ordinal_to_ratings[ordinal] = []
            ordinal_to_ratings[ordinal].append(rating)

        for ordinal, ratings in sorted(ordinal_to_ratings.items()):
            if len(ratings) > 1:
                count = (df['Ordinal_Rating'] == ordinal).sum()
                print(f"Ordinal {ordinal}: {count} records map to {ratings}")

        print()

print()
print("=" * 80)
print("SOLUTION")
print("=" * 80)
print()
print("The issue is that:")
print("1. Records have 790 duplicates that need to be removed")
print("2. The 'Total Count' sums across rating categories")
print("3. Each record is counted once per its rating category")
print()
print("Expected behavior AFTER deduplication:")
print(f"   Current: {len(df):,} records (with duplicates)")
print(f"   After dedup: ~{len(df) - duplicates:,} unique records")
print(f"   Total Count should equal unique records")
print()
print("To fix:")
print("1. Re-run the model (deduplication will apply automatically)")
print("2. The Total Count should then equal the unique record count")
print()
