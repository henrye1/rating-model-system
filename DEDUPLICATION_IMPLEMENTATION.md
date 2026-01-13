# Deduplication Implementation Guide

## Overview

Automatic data deduplication has been added to the Rating Model System to handle duplicate records in the input data. This ensures accurate record counts and prevents double-counting in analysis.

---

## What Was Changed

### Files Modified

1. **[production_system.py](production_system.py)**
   - Added `deduplicate_data()` function at line 196
   - Integrated deduplication in `AutoRetrainer._perform_retrain()` at line 1188
   - Integrated deduplication in `/compare` endpoint at line 1778

2. **[sp_corporate_score.py](sp_corporate_score.py)**
   - Added `deduplicate_data()` function at line 49
   - Integrated deduplication in `__main__` section at line 544

### Files Created

3. **[test_deduplication.py](test_deduplication.py)** - Unit test for deduplication logic
4. **[analyze_duplicates.py](analyze_duplicates.py)** - Tool to analyze duplicate patterns
5. **[check_count_issue.py](check_count_issue.py)** - Quick duplicate checker

---

## How Deduplication Works

### Strategy

The `deduplicate_data()` function implements a smart deduplication strategy:

1. **Identifies duplicates** based on `MoodysID` + `RptDate`
2. **Prefers final ratings** over provisional ratings (those starting with `"(P)"`)
3. **Keeps first occurrence** if both ratings are the same type
4. **Resets indices** for clean sequential numbering
5. **Reports statistics** showing what was removed

### Logic Flow

```python
def deduplicate_data(df: pd.DataFrame, verbose: bool = True) -> pd.DataFrame:
    # 1. Check if required columns exist
    if 'MoodysID' not in df.columns or 'RptDate' not in df.columns:
        return df  # Skip deduplication

    # 2. Mark provisional ratings
    if 'Client Rating' in df.columns:
        df['_is_provisional'] = df['Client Rating'].str.startswith('(P)')
        df = df.sort_values(['MoodysID', 'RptDate', '_is_provisional'])
        # Final ratings (False) come before provisional (True)

    # 3. Remove duplicates, keeping first (which will be final if both exist)
    df_dedup = df.drop_duplicates(subset=['MoodysID', 'RptDate'], keep='first')

    # 4. Clean up and return
    df_dedup = df_dedup.drop('_is_provisional', axis=1, errors='ignore')
    return df_dedup.reset_index(drop=True)
```

### Example Scenarios

| Scenario | Input Records | Output | Reason |
|----------|---------------|--------|--------|
| Identical duplicates | 2x A1 rating | 1x A1 | Keeps first |
| Final + Provisional | A2 + (P)A3 | A2 | Prefers final |
| Multiple duplicates | B1 + (P)B1 + B2 | B1 | Keeps first final |
| No duplicates | Single A1 | A1 | No change |

---

## Where Deduplication Happens

### 1. Production System API (`production_system.py`)

**Location 1: Auto-Retraining (Line 1188)**
```python
# In AutoRetrainer._perform_retrain()
data = pd.read_csv(self.config.input_path, dtype=str)

# Deduplicate data first (before numeric conversion)
print("\n🔍 Checking for duplicate records...")
data = deduplicate_data(data, verbose=True)
```

**Location 2: Model Comparison Endpoint (Line 1778)**
```python
# In /compare endpoint
data = pd.read_csv(config.input_path, dtype=str)

# Deduplicate data
print("\n🔍 Checking for duplicate records...")
data = deduplicate_data(data, verbose=True)
```

### 2. SP Corporate Scoring Script (`sp_corporate_score.py`)

**Location: Main Execution (Line 544)**
```python
df = pd.read_csv(input_path, dtype=str)

# --- Deduplicate data first (before numeric conversion) ---
print("\n🔍 Checking for duplicate records...")
df = deduplicate_data(df, verbose=True)
```

---

## Output Messages

### When Duplicates Are Found

```
🔍 Checking for duplicate records...
📊 Deduplication Summary:
   Initial records: 8,588
   Duplicates removed: 790
   Final records: 7,798
   Retention rate: 90.8%
```

### When No Duplicates Exist

```
🔍 Checking for duplicate records...
✅ No duplicates found - 8,182 unique records
```

---

## Testing the Deduplication

### Run the Unit Test

```bash
python test_deduplication.py
```

**Expected Output:**
```
✅ SUCCESS: Deduplication working correctly!
   - Company A: Kept first of 2 identical records
   - Company B: Kept 'A2' (final) over '(P)A3' (provisional)
   - Company E: Kept 'B1' (final) over '(P)B1' and 'B2'
```

### Check Your Data for Duplicates

```bash
python analyze_duplicates.py
```

This will show:
- Number of duplicate groups
- Distribution of duplicate group sizes
- Example duplicate records with field comparisons

---

## Impact on Your Workflow

### Before Deduplication

- **Input:** 8,588 records (with 790 duplicates)
- **Output:** 8,588 processed records
- **Total Count in Dashboard:** ~8,588

### After Deduplication

- **Input:** 8,588 records
- **Deduplication:** Removes 790 duplicates
- **Output:** 7,798 unique processed records
- **Total Count in Dashboard:** ~7,798

### Expected Results

Your next model run should show:
- ✅ Lower record counts (7,798 instead of 8,588)
- ✅ No duplicate MoodysID + RptDate combinations
- ✅ Final ratings preferred over provisional ratings
- ✅ More accurate analysis metrics

---

## Configuration Options

### Disable Deduplication (Not Recommended)

If you need to disable deduplication temporarily:

**In `production_system.py`:**
```python
# Comment out the deduplication call
# data = deduplicate_data(data, verbose=True)
```

**In `sp_corporate_score.py`:**
```python
# Comment out the deduplication call
# df = deduplicate_data(df, verbose=True)
```

### Adjust Deduplication Behavior

To change which records to keep, modify the `deduplicate_data()` function:

```python
# Keep LAST occurrence instead of FIRST
df_dedup = df.drop_duplicates(subset=['MoodysID', 'RptDate'], keep='last')

# Keep ALL provisionals instead of finals (not recommended)
df = df.sort_values(['MoodysID', 'RptDate', '_is_provisional'], ascending=[True, True, False])
```

---

## Troubleshooting

### Issue: "Cannot deduplicate - MoodysID or RptDate column missing"

**Solution:** Your input file is missing required columns. Check that your CSV has both `MoodysID` and `RptDate` columns.

### Issue: Records still show duplicates after deduplication

**Possible causes:**
1. Duplicates have different dates (not considered duplicates)
2. MoodysID values differ slightly (e.g., leading zeros, spaces)
3. Deduplication was bypassed or disabled

**Check with:**
```bash
python analyze_duplicates.py
```

### Issue: Too many records removed

**Possible causes:**
1. Many companies have both final and provisional ratings (working as designed)
2. Input data has genuine duplicate entries

**Verify with:**
```bash
python check_count_issue.py
```

---

## Best Practices

### 1. Always Check Deduplication Output
When running the model, review the deduplication summary:
- If 0 duplicates: Your source data is clean ✅
- If <5% duplicates: Normal, likely provisional ratings ✅
- If >10% duplicates: Investigate data extraction process ⚠️

### 2. Keep Deduplication Enabled
Unless you have a specific reason to keep duplicates, always leave deduplication enabled.

### 3. Document Data Sources
If your data intentionally includes multiple records per company/date:
- Document why this is the case
- Adjust deduplication logic accordingly
- Update this documentation

### 4. Monitor Over Time
Track duplicate rates across model runs:
- Sudden increase? Check data extraction
- Sudden decrease? Verify source data completeness

---

## Technical Details

### Function Signature

```python
def deduplicate_data(df: pd.DataFrame, verbose: bool = True) -> pd.DataFrame:
    """
    Remove duplicate records from the input data.

    Args:
        df: Input DataFrame with at least MoodysID and RptDate columns
        verbose: If True, prints deduplication statistics

    Returns:
        Deduplicated DataFrame with:
        - Duplicates removed based on MoodysID + RptDate
        - Final ratings preferred over provisional ratings
        - Reset sequential index
    """
```

### Performance

- **Time Complexity:** O(n log n) for sorting + O(n) for duplicate removal
- **Memory:** Creates temporary sorted DataFrame
- **Impact:** Minimal - typically <1 second for 10,000 records

### Dependencies

- `pandas` - DataFrame operations
- No additional packages required

---

## Change History

| Date | Change | Author |
|------|--------|--------|
| 2026-01-13 | Initial implementation | Claude |
| 2026-01-13 | Added to production_system.py | Claude |
| 2026-01-13 | Added to sp_corporate_score.py | Claude |
| 2026-01-13 | Created test suite | Claude |

---

## Related Files

- **[DUPLICATE_RECORDS_ANALYSIS.md](DUPLICATE_RECORDS_ANALYSIS.md)** - Original investigation report
- **[test_deduplication.py](test_deduplication.py)** - Unit tests
- **[analyze_duplicates.py](analyze_duplicates.py)** - Duplicate analysis tool
- **[check_count_issue.py](check_count_issue.py)** - Quick duplicate checker

---

## Support

For questions or issues with deduplication:

1. Run the test suite: `python test_deduplication.py`
2. Analyze your data: `python analyze_duplicates.py`
3. Review deduplication logs in console output
4. Check this documentation for configuration options

---

**Last Updated:** January 13, 2026
**Version:** 1.0.0
**Status:** Production Ready ✅
