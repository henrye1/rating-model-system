# SP Corporate Score File - Issue Resolution

## Problem Identified

The blue squiggly lines in VSCode (Pylance warnings) were caused by **column name mismatches** in the data processing section at the end of [sp_corporate_score.py](sp_corporate_score.py).

## Issues Found and Fixed

### Issue 1: Non-existent Column Names (Lines 541-543)
The code attempted to coerce numeric columns that were **never created** in the output:

**Before (INCORRECT):**
```python
"FinancialRiskAssessment_Original", "FinancialRiskAssessment",
"RN_ROC", "RN_EBITDA_Margin", "RN_FFO", "RN_DebtEBITDA", "RN_IntCov", "RN_Leverage",
"ROC_Bin", "EBITDA_Margin_Bin", "FFO_Bin", "DebtEBITDA_Bin", "IntCov_Bin", "Leverage_Bin",
```

**Problems:**
- `"FinancialRiskAssessment_Original"` - This column is never created in the `sp_corporate_score()` function
- `"RN_ROC"`, `"RN_EBITDA_Margin"`, etc. - The actual output uses **prefixed names**: `"Country_RN_ROC"` and `"CICRA_RN_ROC"`
- `"ROC_Bin"`, `"EBITDA_Margin_Bin"`, etc. - The actual output uses **prefixed names**: `"Country_ROC_Bin"` and `"CICRA_ROC_Bin"`

**After (FIXED):**
```python
"FinancialRiskAssessment", "RN_FinancialRiskAssessment",
# Country_RN columns
"Country_RN_ROC", "Country_RN_EBITDA_Margin", "Country_RN_FFO",
"Country_RN_DebtEBITDA", "Country_RN_IntCov", "Country_RN_Leverage",
"Country_ROC_Bin", "Country_EBITDA_Margin_Bin", "Country_FFO_Bin",
"Country_DebtEBITDA_Bin", "Country_IntCov_Bin", "Country_Leverage_Bin",
# CICRA_RN columns
"CICRA_RN_ROC", "CICRA_RN_EBITDA_Margin", "CICRA_RN_FFO",
"CICRA_RN_DebtEBITDA", "CICRA_RN_IntCov", "CICRA_RN_Leverage",
"CICRA_ROC_Bin", "CICRA_EBITDA_Margin_Bin", "CICRA_FFO_Bin",
"CICRA_DebtEBITDA_Bin", "CICRA_IntCov_Bin", "CICRA_Leverage_Bin",
```

### Issue 2: Missing Columns in Coercion List
Added missing columns that are actually created but weren't in the coercion list:
- `"Country_Bin"` and `"Fin_Bin"` - These are created at line 467 but weren't being coerced to numeric

## What This Fixes

1. **Removes VSCode warnings** - Column names now match what's actually in the DataFrame
2. **Prevents silent failures** - The code was trying to coerce columns that don't exist (which would fail silently)
3. **Ensures proper data types** - All actual numeric columns are now properly converted to float64
4. **Better code organization** - Added comments to group related columns

## Understanding the Two RN Approaches

The file calculates two different Risk Normalization (RN) approaches:

1. **Country_RN_\*** - Uses `country_score` for RN lookup (country-adjusted risk normalization)
2. **CICRA_RN_\*** - Uses `cicra` for RN lookup (industry-adjusted risk normalization)

Both sets include:
- ROC (Return on Capital)
- EBITDA_Margin
- FFO (Funds From Operations)
- DebtEBITDA
- IntCov (Interest Coverage)
- Leverage

Each also has corresponding `_Bin` columns that show which bin the value fell into.

## Other Minor Issues (Not Critical)

There are still some Pylance type warnings on lines 254-279 where `float(row.get(...))` is used. These are **not errors** - just type checker warnings because:
- `row.get()` can theoretically return `None`
- But you provide default values (0 or 0.0), so it never actually returns `None`
- The code works correctly, but Pylance doesn't understand this pattern

To completely eliminate these warnings (optional), you could use the `safe_float()` function that's already defined in the file:

```python
# Instead of:
country_score = float(row.get("Country Score", 0))

# Use:
country_score = safe_float(row.get("Country Score"), default=0.0)
```

But this is **purely cosmetic** - the code functions correctly as-is.

## Testing

After this fix, the code should:
1. Run without errors
2. Properly coerce all numeric columns to float64
3. Export clean CSV files with proper numeric formatting
4. Show fewer/no blue squiggly lines in VSCode

## Summary

**Main fix:** Updated the `calculated_numeric_cols` list (lines 539-577) to match the actual column names created by the `sp_corporate_score()` function.

**Result:** Code now correctly identifies and processes all numeric columns in the output DataFrame.
