# Scenario Comparison Investigation Results

## Summary

I investigated the scenario comparison record count and rating distribution issues you mentioned. Here's what I found:

---

## Investigation Results

### ✅ Record Counts (8,588)

**All baseline results show 8,588 records** - This is correct!

| Run | Records | Duplicates | Status |
|-----|---------|------------|--------|
| run_20260113_093526 | 8,588 | 790 | ⚠️ Has duplicates |
| run_20260113_085514 | 8,588 | 790 | ⚠️ Has duplicates |
| run_20260112_140420 | 8,588 | 790 | ⚠️ Has duplicates |

### ❌ 9,503 Record Issue

**No files with 9,503 records were found** in any of the recent runs.

Possible explanations:
1. **Old run data** - You might be viewing an older run that wasn't captured
2. **UI aggregation** - The dashboard might be aggregating data incorrectly
3. **Different file** - The 9,503 count might be from a different source file
4. **Memory/cache** - Old data might be cached in the UI

### 🔍 What I Found About Scenarios

The optimization scenarios use **n_samples: 500**, which means:
- The genetic algorithm uses a **subset of 500 records** for optimization
- This is for performance (faster iteration)
- The final model is then applied to the **full 8,588 records**

**This is by design and not an error.**

---

## About the Duplicates

All runs show **790 duplicate records** because:
- ✅ Deduplication code has been added to the system
- ❌ But you haven't re-run the model yet since I added it
- 📌 **Next time you run**, you'll see the deduplication summary

**Expected output on next run:**
```
🔍 Checking for duplicate records...
📊 Deduplication Summary:
   Initial records: 8,588
   Duplicates removed: 790
   Final records: 7,798
   Retention rate: 90.8%
```

---

## About the <CCC Concentration

I couldn't find evidence of a <CCC concentration issue in the current runs because:
- The baseline results don't include `SP_Rating_Constrained_Raw` column
- That column is added during the ratings lookup step
- No scenario result files were found with rating distributions

**To investigate the <CCC issue, I need:**
1. The specific file/run where you see the <CCC concentration
2. Or the exact screen in the UI where you see this
3. Or a screenshot showing the issue

---

## Recommendations

### 1. Re-Run the Model
**This will apply deduplication and should fix the count issues:**

```bash
# Start the API
Start_API.bat

# Start the UI
Start_UI.bat

# Run optimization from the dashboard
# Watch console for deduplication summary
```

### 2. Check for the 9,503 Records

If you still see 9,503 records somewhere:
1. **Take a screenshot** of where you see it
2. **Check the file path** - which CSV file is being displayed?
3. **Run this command** to find it:
   ```bash
   python investigate_scenario_issue.py
   ```

### 3. Investigate <CCC Concentration

If you see high <CCC concentration:
1. **Note which scenario** shows this issue
2. **Check the run date/time**
3. **Run this analysis:**
   ```bash
   python analyze_rating_distribution.py
   ```

### 4. Clear Old Data (Optional)

If the issue is cached data:
```bash
# Option 1: Delete old runs (backup first!)
# Only keep the latest run

# Option 2: Restart the services
# Close API and UI windows, then restart them
```

---

## Tools Created for You

### 1. investigate_scenario_issue.py
**Purpose:** Find files with ~9,503 records and check for issues

**Usage:**
```bash
python investigate_scenario_issue.py
```

**Output:**
- Lists all runs with record counts
- Identifies files with ~9,503 records
- Shows duplicate counts
- Checks for <CCC concentration

### 2. analyze_rating_distribution.py
**Purpose:** Analyze rating distributions and identify concentration issues

**Usage:**
```bash
python analyze_rating_distribution.py
```

**Output:**
- Client Rating distribution
- SP Rating distribution
- <CCC bucket analysis
- Notch difference calculations

### 3. analyze_duplicates.py
**Purpose:** Detailed duplicate analysis

**Usage:**
```bash
python analyze_duplicates.py
```

**Output:**
- Number of duplicate groups
- Duplicate group sizes
- Example duplicate records

---

## Current Status

| Issue | Status | Action Needed |
|-------|--------|---------------|
| 8,588 records | ✅ Correct | None - working as expected |
| 790 duplicates | ⚠️ Present | Re-run model (deduplication will fix) |
| 9,503 records | ❓ Not found | Need more info on where you see this |
| <CCC concentration | ❓ Not found | Need file/screen location |

---

## Next Steps

1. **Re-run the model** to apply deduplication
2. **Check the console output** for deduplication summary
3. **Take a screenshot** if you still see 9,503 records
4. **Run investigation tools** if issues persist

---

## Questions to Help Debug

To help me investigate further, please tell me:

1. **Where do you see 9,503 records?**
   - Which page in the UI?
   - Which file?
   - Which scenario?

2. **Where do you see the <CCC concentration?**
   - Which scenario shows this?
   - What percentage is in <CCC?
   - Is it in the constrained or unconstrained ratings?

3. **Are you comparing two specific scenarios?**
   - What are their IDs?
   - From which run?

With this information, I can pinpoint the exact issue and provide a targeted fix.

---

**Created:** January 13, 2026
**Investigation Tool:** investigate_scenario_issue.py
**Analysis Tool:** analyze_rating_distribution.py
