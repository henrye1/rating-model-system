#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Investigate scenario comparison record count and rating distribution issues
"""
import pandas as pd
import json
import os
import sys
import io
from pathlib import Path

# Set UTF-8 encoding for Windows console
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

print("=" * 80)
print("SCENARIO COMPARISON INVESTIGATION")
print("=" * 80)
print()

# Find all runs
runs_dir = Path("output/runs")
if not runs_dir.exists():
    print("❌ No runs directory found")
    sys.exit(1)

all_runs = sorted([d for d in runs_dir.iterdir() if d.is_dir()], reverse=True)

print(f"Found {len(all_runs)} runs")
print()

for run_dir in all_runs[:3]:  # Check last 3 runs
    print("=" * 80)
    print(f"📁 RUN: {run_dir.name}")
    print("=" * 80)
    print()

    # Check for baseline results
    baseline_file = run_dir / "02_baseline_results.csv"
    if baseline_file.exists():
        df = pd.read_csv(baseline_file)
        print(f"✅ Baseline Results: {len(df):,} records")

        # Check for duplicates
        if 'MoodysID' in df.columns and 'RptDate' in df.columns:
            dupes = df.duplicated(subset=['MoodysID', 'RptDate'], keep=False).sum()
            if dupes > 0:
                print(f"   ⚠️ Contains {dupes} duplicate records")
            else:
                print(f"   ✅ No duplicates")
    else:
        print("❌ No baseline results found")

    # Check for scenarios
    scenarios_file = run_dir / "04_optimization_scenarios.json"
    if scenarios_file.exists():
        with open(scenarios_file, 'r') as f:
            scenarios = json.load(f)

        print(f"\n📊 Found {len(scenarios)} optimization scenarios:")
        print()

        for i, scenario in enumerate(scenarios[:5]):
            print(f"   Scenario {i+1}:")
            print(f"      ID: {scenario.get('scenario_id', 'N/A')}")
            print(f"      Rank: {scenario.get('rank', 'N/A')}")

            metrics = scenario.get('metrics', {})
            print(f"      MAE: {metrics.get('mae', 'N/A')}")
            print(f"      Correlation: {metrics.get('correlation', 'N/A')}")

            # Check if there's individual scenario data
            scenario_id = scenario.get('scenario_id')
            if scenario_id:
                scenario_file = run_dir / f"{scenario_id}_results.csv"
                if scenario_file.exists():
                    scenario_df = pd.read_csv(scenario_file)
                    print(f"      Records: {len(scenario_df):,}")

                    # Check for rating distribution
                    if 'SP_Rating_Constrained_Raw' in scenario_df.columns:
                        ccc_count = (scenario_df['SP_Rating_Constrained_Raw'] == '<CCC').sum()
                        ccc_pct = (ccc_count / len(scenario_df)) * 100
                        if ccc_pct > 10:
                            print(f"      ⚠️ HIGH <CCC concentration: {ccc_count} ({ccc_pct:.1f}%)")
            print()

    # Check for comparison
    comparison_file = run_dir / "05_scenario_comparison.json"
    if comparison_file.exists():
        print(f"✅ Scenario comparison exists")

        with open(comparison_file, 'r') as f:
            comparison = json.load(f)

        baseline = comparison.get('baseline', {})
        print(f"\n📈 Baseline Metrics:")
        for key, value in baseline.items():
            if isinstance(value, (int, float)):
                print(f"   {key}: {value}")

        scenarios_comp = comparison.get('scenarios', [])
        if scenarios_comp:
            print(f"\n📊 Top Scenarios Comparison:")
            for sc in scenarios_comp[:3]:
                print(f"\n   Rank {sc.get('rank')}:")
                print(f"      ID: {sc.get('scenario_id')}")
                metrics = sc.get('metrics', {})
                for key, value in metrics.items():
                    if isinstance(value, (int, float)):
                        print(f"      {key}: {value}")

    print()

print()
print("=" * 80)
print("CHECKING FOR 9503 RECORD ISSUE")
print("=" * 80)
print()

# Look for any CSV files with ~9503 records
print("Searching for files with ~9503 records...")
print()

for run_dir in all_runs:
    for csv_file in run_dir.glob("*.csv"):
        try:
            df = pd.read_csv(csv_file)
            record_count = len(df)

            # Check if it's around 9503 (within 100 records)
            if 9400 <= record_count <= 9600:
                print(f"⚠️ FOUND: {csv_file}")
                print(f"   Records: {record_count:,}")

                # Check for <CCC concentration
                if 'SP_Rating_Constrained_Raw' in df.columns:
                    rating_dist = df['SP_Rating_Constrained_Raw'].value_counts()
                    ccc_count = rating_dist.get('<CCC', 0)
                    ccc_pct = (ccc_count / record_count) * 100

                    print(f"   <CCC count: {ccc_count} ({ccc_pct:.1f}%)")

                    if ccc_pct > 10:
                        print(f"   ❌ HIGH <CCC CONCENTRATION!")

                # Check for duplicates
                if 'MoodysID' in df.columns and 'RptDate' in df.columns:
                    dupes = df.duplicated(subset=['MoodysID', 'RptDate'], keep=False).sum()
                    print(f"   Duplicates: {dupes}")

                print()
        except Exception as e:
            continue

print()
print("=" * 80)
print("DIAGNOSIS & RECOMMENDATIONS")
print("=" * 80)
print()

print("ISSUE 1: Different record counts (8588 vs 9503)")
print("-" * 80)
print("Possible causes:")
print("  1. One dataset has deduplication applied, the other doesn't")
print("  2. Different runs used different input files")
print("  3. Data processing step is creating duplicates")
print("  4. Scenario optimization is generating extra records (shouldn't happen)")
print()
print("To fix:")
print("  • Ensure deduplication runs in ALL data loading steps")
print("  • Verify both scenarios use the same input data")
print("  • Check if scenario comparison is loading wrong files")
print()

print("ISSUE 2: High concentration in <CCC bucket")
print("-" * 80)
print("Possible causes:")
print("  1. Incorrect calibration parameters")
print("  2. RN transformation applying incorrectly")
print("  3. Score calculation error")
print("  4. Rating lookup table mismatch")
print()
print("To fix:")
print("  • Verify CALIB_A, CALIB_B, CALIB_C values")
print("  • Check RN lookup table")
print("  • Review BusinessRiskAssessment and FinancialRiskAssessment calculations")
print("  • Compare score distributions between scenarios")
print()

print("NEXT STEPS:")
print("-" * 80)
print("1. Re-run the model with deduplication enabled")
print("2. Check console output for deduplication summary")
print("3. Compare record counts across all scenarios")
print("4. If <CCC issue persists, check calibration parameters")
print()
