#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Analyze rating distribution and identify concentration issues
"""
import pandas as pd
import sys
import io

# Set UTF-8 encoding for Windows console
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

print("=" * 80)
print("RATING DISTRIBUTION ANALYSIS")
print("=" * 80)
print()

# Check multiple runs to compare
runs = [
    "output/runs/run_20260113_085514/02_baseline_results.csv",
    "output/runs/run_20260113_093526/02_baseline_results.csv"
]

for run_file in runs:
    try:
        print(f"📁 Analyzing: {run_file}")
        print("-" * 80)

        df = pd.read_csv(run_file)
        total_records = len(df)

        print(f"Total records: {total_records:,}")
        print()

        # Analyze Client Rating distribution
        if 'Client Rating' in df.columns:
            print("CLIENT RATING DISTRIBUTION:")
            rating_dist = df['Client Rating'].value_counts().sort_index()
            print(rating_dist.to_string())
            print()

        # Analyze SP_Rating_Constrained_Raw distribution
        if 'SP_Rating_Constrained_Raw' in df.columns:
            print("SP_RATING_CONSTRAINED_RAW DISTRIBUTION:")
            sp_rating_dist = df['SP_Rating_Constrained_Raw'].value_counts().sort_index()
            print(sp_rating_dist.to_string())
            print()

            # Check for <CCC concentration
            ccc_count = sp_rating_dist.get('<CCC', 0)
            ccc_pct = (ccc_count / total_records) * 100

            if ccc_count > 0:
                print(f"⚠️ <CCC BUCKET ANALYSIS:")
                print(f"   Count: {ccc_count:,}")
                print(f"   Percentage: {ccc_pct:.2f}%")
                print()

                if ccc_pct > 10:
                    print("   ❌ HIGH CONCENTRATION in <CCC bucket!")
                    print(f"      This is unusually high ({ccc_pct:.1f}% of records)")
                    print()

                    # Show sample of records in <CCC
                    ccc_records = df[df['SP_Rating_Constrained_Raw'] == '<CCC']
                    print("   Sample records in <CCC bucket:")
                    sample_cols = ['MoodysID', 'Moodys_Legal_Name', 'Client Rating',
                                   'SP_Corporate', 'BusinessRiskAssessment', 'FinancialRiskAssessment']
                    available_cols = [c for c in sample_cols if c in ccc_records.columns]
                    print(ccc_records[available_cols].head(10).to_string(index=False))
                    print()

        # Analyze SP_Rating_Unconstrained_Raw distribution
        if 'SP_Rating_Unconstrained_Raw' in df.columns:
            print("SP_RATING_UNCONSTRAINED_RAW DISTRIBUTION:")
            sp_uncon_dist = df['SP_Rating_Unconstrained_Raw'].value_counts().sort_index()
            print(sp_uncon_dist.to_string())
            print()

        # Check for rating mismatches (Client Rating vs SP Rating)
        if 'Client Rating' in df.columns and 'SP_Rating_Constrained_Raw' in df.columns:
            # Convert ratings to numeric for comparison
            from sp_corporate_score import RATING_TO_NUM

            df['Client_Numeric'] = df['Client Rating'].map(RATING_TO_NUM)

            # Simple mapping for SP ratings (assuming they use standard notation)
            sp_to_num = {
                'AAA': 1.0, 'AA+': 1.5, 'AA': 2.0, 'AA-': 2.5,
                'A+': 3.0, 'A': 3.5, 'A-': 4.0,
                'BBB+': 4.5, 'BBB': 5.0, 'BBB-': 5.5,
                'BB+': 6.0, 'BB': 6.5, 'BB-': 7.0,
                'B+': 7.5, 'B': 8.0, 'B-': 8.5,
                'CCC+': 9.0, 'CCC': 9.5, '<CCC': 10.0
            }

            df['SP_Numeric'] = df['SP_Rating_Constrained_Raw'].map(sp_to_num)

            # Calculate notch difference
            df['Notch_Diff'] = (df['SP_Numeric'] - df['Client_Numeric']) * 2  # *2 because each full notch = 0.5

            print("RATING COMPARISON ANALYSIS:")
            print(f"Average notch difference: {df['Notch_Diff'].mean():.2f} notches")
            print(f"Median notch difference: {df['Notch_Diff'].median():.2f} notches")
            print()

            # Show distribution of differences
            print("Notch difference distribution:")
            diff_dist = df['Notch_Diff'].value_counts().sort_index()
            print(diff_dist.head(20).to_string())
            print()

        print("=" * 80)
        print()

    except FileNotFoundError:
        print(f"❌ File not found: {run_file}")
        print()
        continue
    except Exception as e:
        print(f"❌ Error analyzing {run_file}: {str(e)}")
        import traceback
        traceback.print_exc()
        print()
        continue

print()
print("RECOMMENDATIONS:")
print("-" * 80)
print()
print("If you see high concentration in <CCC bucket:")
print("  1. Check if the score calculation is correct")
print("  2. Verify calibration parameters (CALIB_A, CALIB_B, CALIB_C)")
print("  3. Review the RN transformation logic")
print("  4. Compare against expected rating distribution")
print()
print("If you see 9503 records instead of 8588:")
print("  1. This suggests data is being duplicated during processing")
print("  2. Check if deduplication is running (should show in console)")
print("  3. Run: python check_count_issue.py")
print("  4. Verify the deduplication was applied")
print()
