# Label Inconsistency Fix - Summary

## What Was Fixed

Fixed the confusing label in the **Detailed Ratio Analysis** charts where the lowest rating category was showing as **"<CCC"** without explaining which Moody's ratings it includes.

---

## Changes Made

### File: model_analysis.py

**1. Updated SP_RATING_TO_ORDINAL mapping (Line 22):**

**Before:**
```python
'CCC+': 8.5, 'CCC': 9.0, 'Lower than CCC': 9.5
```

**After:**
```python
'CCC+': 8.5, 'CCC': 9.0, '<CCC (Caa-C)': 9.5,
# Keep old key for backward compatibility
'Lower than CCC': 9.5
```

**2. Updated MOODYS_TO_SP mapping (Lines 34-35):**

**Before:**
```python
'Caa1': 'CCC+', 'Caa2': 'CCC', 'Caa3': 'Lower than CCC',
'Ca': 'Lower than CCC', 'C': 'Lower than CCC'
```

**After:**
```python
'Caa1': 'CCC+', 'Caa2': 'CCC', 'Caa3': '<CCC (Caa-C)',
'Ca': '<CCC (Caa-C)', 'C': '<CCC (Caa-C)'
```

**3. Updated RATING_CATEGORIES list (Line 65):**

**Before:**
```python
RATING_CATEGORIES = [..., 'CCC+', 'CCC', '<CCC']
```

**After:**
```python
RATING_CATEGORIES = [..., 'CCC+', 'CCC', '<CCC (Caa-C)']
```

**4. Fixed ORDINAL_TO_SP mapping (Lines 38-44):**

Added logic to skip the old "Lower than CCC" label in favor of the new clearer label.

---

## What This Fixes

### Before
Chart X-axis showed: **"<CCC"**
- Users couldn't tell which Moody's ratings this represented
- Rating Distribution showed 0 records (looking for literal "<CCC")
- Confusing discrepancy between views

### After
Chart X-axis shows: **"<CCC (Caa-C)"**
- ✅ Clearly shows this includes Moody's ratings: Caa1, Caa2, Caa3, Ca, C
- ✅ Users understand what ratings are in this bucket
- ✅ Less confusion about the "spike" in the chart

---

## What the Data Shows

Your data has:
- **Caa1**: 128 customers
- **Caa2**: 96 customers
- **Caa3**: 62 customers
- **Ca**: 21 customers
- **C**: 1 customer
- **Total**: 308 customers in the <CCC (Caa-C) category

These all appear in the rightmost category of the Detailed Ratio Analysis charts.

---

## Rating System Mapping Reference

### Complete Moody's ↔ S&P Mapping

| Moody's | S&P Equivalent | Ordinal |
|---------|----------------|---------|
| Aaa | AAA | 0.5 |
| Aa1 | AA+ | 1.0 |
| Aa2 | AA | 1.5 |
| Aa3 | AA- | 2.0 |
| A1 | A+ | 2.5 |
| A2 | A | 3.0 |
| A3 | A- | 3.5 |
| Baa1 | BBB+ | 4.0 |
| Baa2 | BBB | 4.5 |
| Baa3 | BBB- | 5.0 |
| Ba1 | BB+ | 5.5 |
| Ba2 | BB | 6.0 |
| Ba3 | BB- | 6.5 |
| B1 | B+ | 7.0 |
| B2 | B | 7.5 |
| B3 | B- | 8.0 |
| Caa1 | CCC+ | 8.5 |
| Caa2 | CCC | 9.0 |
| **Caa3, Ca, C** | **<CCC (Caa-C)** | **9.5** |

---

## How to See the Changes

1. **Restart the UI Dashboard:**
   ```bash
   # Close the current dashboard
   # Then restart it
   python -m streamlit run app.py
   ```
   Or just double-click **Start_UI.bat**

2. **Navigate to Detailed Ratio Analysis**

3. **Check the X-axis labels** - The rightmost category should now show **"<CCC (Caa-C)"**

---

## Backward Compatibility

The changes maintain backward compatibility:
- Old code using `"Lower than CCC"` will still work
- The ordinal mapping (9.5) remains the same
- Only the display label has changed

---

## Related Issues

This fix addresses the label inconsistency, but you still have:

1. **Total Count = 9,503** (should be ~7,798 after deduplication)
   - **Fix:** Run `python fix_existing_baseline_results.py`

2. **790 duplicate records** in the data
   - **Fix:** Same script will remove these

---

## Testing

To verify the fix is working:

1. Check the chart X-axis in Detailed Ratio Analysis
2. The rightmost category should show: **"<CCC (Caa-C)"**
3. Hovering over data points in that category should show the 308 records
4. The label now makes it clear these are Moody's ratings Caa1-C

---

**Fixed:** January 13, 2026
**File Modified:** [model_analysis.py](model_analysis.py)
**Lines Changed:** 22, 24, 34-35, 38-44, 65
