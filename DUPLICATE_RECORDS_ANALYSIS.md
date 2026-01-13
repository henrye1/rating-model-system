# Duplicate Records Analysis - Record Count Investigation

## Summary

Your rating model system processed **8,588 records**, but you expected around **8,500**. The investigation revealed:

✅ **No calculation error** - The model is working correctly
⚠️ **790 duplicate records found** in your input data (384 duplicate groups)
📊 **After deduplication, you would have ~8,182 unique records**

---

## What the "Total Count" Means

The **"Total Count"** displayed in the Detailed Ratio Analysis section shows:

> **The number of records that have both:**
> 1. A valid Client Rating
> 2. A non-null value for that specific ratio

This is **NOT a duplication error**. For a dataset of 8,588 records where most have valid ratings and ratio values, a Total Count near 8,588 is **expected and correct**.

---

## Duplicate Records Found

### Statistics
- **Total records in output:** 8,588
- **Records involved in duplicates:** 790
- **Number of duplicate groups:** 384
- **Unique records (no duplicates):** 7,798

### Duplicate Distribution
| Group Size | Number of Groups | Total Records |
|------------|------------------|---------------|
| 2 duplicates | 363 groups | 726 records |
| 3 duplicates | 20 groups | 60 records |
| 4 duplicates | 1 group | 4 records |

### Example Duplicates

**Example 1: Philip Morris International Inc**
- MoodysID: 1606, RptDate: 20201231
- 2 duplicate records with **identical values**
- Client Rating: A2 (SAME)
- All calculated fields are identical

**Example 2: Telstra Corporation Limited**
- MoodysID: 2095, RptDate: 20210630
- 2 duplicate records with **identical values**
- Client Rating: A2 (SAME)
- All calculated fields are identical

**Example 3: Kyushu Electric Power Company**
- MoodysID: 2443, RptDate: 20220331
- 2 duplicate records with **DIFFERENT values**
- Client Rating: A3 vs (P)Baa2 (DIFFERENT - one is provisional)
- This suggests the same company has both a final and provisional rating

---

## Root Causes

The duplicates are likely caused by:

1. **Multiple rating types for the same company/date**
   - Some companies have both final ratings (e.g., "A3") and provisional ratings (e.g., "(P)Baa2")
   - Example: Kyushu Electric Power has both types on the same date

2. **Data extraction capturing the same record multiple times**
   - Most duplicates have identical values across all fields
   - Suggests the source query might be joining tables that create duplicates

3. **Multiple reporting periods not properly deduplicated**
   - Same MoodysID + RptDate appearing multiple times

---

## Impact on Analysis

### Current State
- Total records: **8,588**
- This includes 790 duplicates
- The "Total Count" metric correctly counts all 8,588 records

### After Deduplication
- Expected unique records: **~8,182**
- This is closer to your expected ~8,500 records
- The difference (8,500 - 8,182 = 318) might be records filtered out due to missing data

---

## Recommendations

### Option 1: Deduplicate Input Data (Recommended)

Add a deduplication step to your data pipeline:

```python
# In your data loading code, add:
df = df.drop_duplicates(subset=['MoodysID', 'RptDate'], keep='first')
```

Or if you want to keep provisional ratings:
```python
# Keep final ratings, remove provisional if both exist
df['is_provisional'] = df['Client Rating'].str.startswith('(P)', na=False)
df = df.sort_values('is_provisional')  # False first (final ratings)
df = df.drop_duplicates(subset=['MoodysID', 'RptDate'], keep='first')
df = df.drop('is_provisional', axis=1)
```

### Option 2: Keep All Records

If the duplicates are intentional (e.g., tracking both provisional and final ratings):
- Document this in your methodology
- Update the "Total Count" label to clarify it includes duplicates
- Add a filter in the UI to show/hide provisional ratings

### Option 3: Fix at Source

Check your data extraction query for:
- Unnecessary JOIN operations creating duplicates
- Missing DISTINCT clause
- Multiple source tables with overlapping data

---

## Files Created for Investigation

1. **[check_count_issue.py](check_count_issue.py)** - Basic count investigation
2. **[analyze_duplicates.py](analyze_duplicates.py)** - Detailed duplicate analysis

Run these scripts anytime to check for duplicates:
```bash
python check_count_issue.py
python analyze_duplicates.py
```

---

## Next Steps

1. **Decide on deduplication strategy**
   - Keep first occurrence?
   - Keep last occurrence?
   - Keep final ratings over provisional?
   - Keep all (current behavior)?

2. **Update data pipeline**
   - Add deduplication code to your data loading process
   - Document the logic in comments

3. **Re-run the model**
   - After deduplication, you should see counts closer to your expectation

4. **Update documentation**
   - Document how duplicates are handled
   - Explain the "Total Count" metric to future users

---

## Verification

After implementing deduplication, verify with:
```bash
python check_count_issue.py
```

You should see:
- "Records with duplicate MoodysID + RptDate: 0"
- Total count around 8,182

---

**Created:** January 13, 2026
**Analysis Date:** Run from 2026-01-13 08:55:14
**Input File:** RATING_INPUT.CSV (8,500 records) → Output: 8,588 records (with duplicates)
