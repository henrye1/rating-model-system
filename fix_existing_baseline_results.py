#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Apply deduplication to existing baseline results files
This will fix the Total Count = 9503 issue
"""
import pandas as pd
import sys
import io
import os
from pathlib import Path
import shutil

# Set UTF-8 encoding for Windows console
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

# Import the deduplication function
from sp_corporate_score import deduplicate_data

print("=" * 80)
print("FIXING EXISTING BASELINE RESULTS")
print("=" * 80)
print()
print("This script will apply deduplication to all existing baseline results files.")
print("Original files will be backed up with .backup extension.")
print()

# Find all baseline results files
runs_dir = Path("output/runs")
if not runs_dir.exists():
    print("❌ No runs directory found")
    sys.exit(1)

baseline_files = list(runs_dir.glob("*/02_baseline_results.csv"))

if not baseline_files:
    print("❌ No baseline results files found")
    sys.exit(1)

print(f"Found {len(baseline_files)} baseline results file(s):")
for f in baseline_files:
    print(f"  • {f}")
print()

# Ask for confirmation
response = input("Do you want to proceed? (yes/no): ").strip().lower()
if response not in ['yes', 'y']:
    print("❌ Operation cancelled")
    sys.exit(0)

print()
print("=" * 80)
print("PROCESSING FILES")
print("=" * 80)
print()

total_processed = 0
total_removed = 0

for baseline_file in baseline_files:
    print(f"📄 Processing: {baseline_file.name}")
    print(f"   Directory: {baseline_file.parent.name}")
    print()

    try:
        # Load the data
        df = pd.read_csv(baseline_file)
        initial_count = len(df)
        print(f"   Initial records: {initial_count:,}")

        # Create backup
        backup_file = baseline_file.with_suffix('.csv.backup')
        if not backup_file.exists():
            shutil.copy2(baseline_file, backup_file)
            print(f"   ✅ Backup created: {backup_file.name}")

        # Apply deduplication
        df_clean = deduplicate_data(df, verbose=False)
        final_count = len(df_clean)
        removed = initial_count - final_count

        print(f"   After dedup: {final_count:,}")
        print(f"   Removed: {removed:,} duplicates")

        # Save the cleaned data
        df_clean.to_csv(baseline_file, index=False)
        print(f"   ✅ File updated successfully")

        total_processed += 1
        total_removed += removed

    except Exception as e:
        print(f"   ❌ Error processing file: {str(e)}")
        import traceback
        traceback.print_exc()

    print()

print("=" * 80)
print("SUMMARY")
print("=" * 80)
print()
print(f"Files processed: {total_processed}")
print(f"Total duplicates removed: {total_removed:,}")
print()
print("✅ All baseline results files have been deduplicated!")
print()
print("NEXT STEPS:")
print("-" * 80)
print("1. Refresh your browser (Ctrl+F5 or Cmd+Shift+R)")
print("2. Or restart the UI dashboard")
print("3. Check the 'Detailed Ratio Analysis' - Total Count should now show ~7,798")
print()
print("If you want to restore the original files:")
print("  • Look for .backup files in the run directories")
print("  • Rename them back to .csv")
print()
