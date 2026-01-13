#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Test the deduplication function with sample data
"""
import pandas as pd
import numpy as np
import sys
import io

# Set UTF-8 encoding for Windows console
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

# Import the deduplicate function from sp_corporate_score
from sp_corporate_score import deduplicate_data

print("=" * 70)
print("TESTING DEDUPLICATION FUNCTION")
print("=" * 70)
print()

# Create test data with known duplicates
test_data = pd.DataFrame({
    'MoodysID': [1, 1, 2, 2, 3, 4, 5, 5, 5],
    'RptDate': [20200101, 20200101, 20210101, 20210101, 20220101, 20220101, 20230101, 20230101, 20230101],
    'Moodys_Legal_Name': ['Company A', 'Company A', 'Company B', 'Company B', 'Company C', 'Company D', 'Company E', 'Company E', 'Company E'],
    'Client Rating': ['A1', 'A1', 'A2', '(P)A3', 'Baa1', 'Baa2', 'B1', '(P)B1', 'B2'],
    'SP_Corporate': [4.0, 4.0, 4.5, 5.0, 5.5, 6.0, 7.0, 7.0, 7.5],
    'BusinessRiskAssessment': [3.5, 3.5, 4.0, 4.5, 5.0, 5.5, 6.5, 6.5, 7.0]
})

print("TEST DATA (with duplicates):")
print("-" * 70)
print(test_data.to_string(index=False))
print()
print(f"Initial records: {len(test_data)}")
print()

# Apply deduplication
print("APPLYING DEDUPLICATION:")
print("-" * 70)
deduped_data = deduplicate_data(test_data, verbose=True)
print()

print("DEDUPLICATED DATA:")
print("-" * 70)
print(deduped_data.to_string(index=False))
print()

# Verify results
print("VERIFICATION:")
print("-" * 70)
print(f"✅ Initial records: 9")
print(f"✅ Expected after dedup: 5 (keeping final ratings)")
print(f"✅ Actual after dedup: {len(deduped_data)}")
print()

expected_ratings = ['A1', 'A2', 'Baa1', 'Baa2', 'B1']
actual_ratings = deduped_data['Client Rating'].tolist()

print("Expected ratings (final over provisional):")
print(f"   {expected_ratings}")
print("Actual ratings:")
print(f"   {actual_ratings}")
print()

if actual_ratings == expected_ratings:
    print("✅ SUCCESS: Deduplication working correctly!")
    print("   - Company A: Kept first of 2 identical records")
    print("   - Company B: Kept 'A2' (final) over '(P)A3' (provisional)")
    print("   - Company C: Single record, no duplicates")
    print("   - Company D: Single record, no duplicates")
    print("   - Company E: Kept 'B1' (final) over '(P)B1' and 'B2'")
else:
    print("❌ FAILED: Deduplication not working as expected")
    print(f"   Expected: {expected_ratings}")
    print(f"   Got: {actual_ratings}")

print()
print("=" * 70)
print("TEST COMPLETE")
print("=" * 70)
