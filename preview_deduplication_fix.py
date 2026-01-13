#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Preview what will happen when deduplication is applied to baseline results
"""
import pandas as pd
import sys
import io
from pathlib import Path

# Set UTF-8 encoding for Windows console
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

from sp_corporate_score import deduplicate_data

print("=" * 80)
print("PREVIEW: DEDUPLICATION FIX")
print("=" * 80)
print()
print("This shows what will happen when deduplication is applied.")
print("No files will be modified - this is just a preview.")
print()

# Find all baseline results files
runs_dir = Path("output/runs")
baseline_files = list(runs_dir.glob("*/02_baseline_results.csv"))

print(f"Found {len(baseline_files)} baseline results file(s)")
print()

for baseline_file in baseline_files:
    print("=" * 80)
    print(f"📄 {baseline_file.parent.name}/{baseline_file.name}")
    print("=" * 80)

    # Load and analyze
    df = pd.read_csv(baseline_file)

    print(f"Current records: {len(df):,}")

    # Check for duplicates
    dupes = df.duplicated(subset=['MoodysID', 'RptDate'], keep=False).sum()
    print(f"Duplicate records: {dupes:,}")

    # Preview deduplication
    df_clean = deduplicate_data(df, verbose=False)

    print(f"After dedup: {len(df_clean):,}")
    print(f"Will remove: {len(df) - len(df_clean):,} duplicates")
    print()

    # Show what the Total Count would be
    if 'Return on Capital (%)' in df_clean.columns and 'Client Rating' in df_clean.columns:
        # Simulate the count calculation
        from sp_corporate_score import RATING_TO_NUM
        df_clean['Ordinal_Rating'] = df_clean['Client Rating'].map(RATING_TO_NUM)

        non_null_count = df_clean['Return on Capital (%)'].notna().sum()
        print(f"📊 Example: Return on Capital (%)")
        print(f"   Records with non-null values: {non_null_count:,}")
        print(f"   Current Total Count in UI: 9,503")
        print(f"   Expected Total Count after fix: ~{non_null_count:,}")

    print()

print()
print("=" * 80)
print("TO APPLY THIS FIX")
print("=" * 80)
print()
print("Run: python fix_existing_baseline_results.py")
print()
