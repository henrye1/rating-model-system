# Environment Setup Guide

This guide explains how to configure the Rating Model System for different PCs with different file paths.

## Overview

The system now uses environment variables to manage file paths, making it easy to run the same codebase on multiple PCs without manually editing code files.

## Initial Setup (One Time)

### 1. Install Required Package

First, install the `python-dotenv` package:

```bash
pip install python-dotenv
```

### 2. Create Your Environment File

Copy the example environment file to create your own configuration:

```bash
copy .env.example .env
```

**IMPORTANT:** The `.env` file is in `.gitignore` and should never be committed to version control, as it contains PC-specific paths.

## Configuration for Each PC

Edit the `.env` file with paths specific to your PC. Here's what you need to update:

### Critical Paths (MUST BE UPDATED)

These paths **must** be set correctly for the system to work:

1. **EXCEL_INPUT_PATH** - Path to your SP corporate results Excel file
   - Typically in your OneDrive folder
   - Example: `C:\Users\YourName\OneDrive - Company\Desktop\...\SP_corporate_results.xlsx`

2. **PD_MAP_PATH** - Path to your PD Calibration Map CSV
   - Typically in your OneDrive folder
   - Example: `C:\Users\YourName\OneDrive - Company\Desktop\...\PD Calibration Map.csv`

3. **OUTPUT_DIR** - Directory where all output files will be saved
   - Example: `C:\Users\YourName\rating-model-system\output`

### Example .env for PC1

```env
# PC1 Configuration
PROJECT_ROOT=c:\Users\APR\rating-model-system
OUTPUT_DIR=c:\Users\APR\rating-model-system\output
EXCEL_INPUT_PATH=C:\Users\APR\OneDrive - Anchor Point Risk (Pty) Ltd\Desktop\LARGE CORPORATE VALIDATION\COLAB BUILD\100. PYTHON OUTPUT FROM DATABASE\1. RESULTS FILES\SP_corporate_results_he_challenger3_vPython_Analysis-Henry-Desktop.xlsx
PD_MAP_PATH=C:\Users\APR\OneDrive - Anchor Point Risk (Pty) Ltd\Desktop\LARGE CORPORATE VALIDATION\COLAB BUILD\100. PYTHON OUTPUT FROM DATABASE\2. LOOKUP FILES\PD Calibration Map.csv
PC_NAME=PC1
```

### Example .env for PC2

```env
# PC2 Configuration
PROJECT_ROOT=D:\Projects\rating-model-system
OUTPUT_DIR=D:\Projects\rating-model-system\output
EXCEL_INPUT_PATH=D:\OneDrive\Desktop\Data\SP_corporate_results.xlsx
PD_MAP_PATH=D:\OneDrive\Desktop\Data\PD Calibration Map.csv
PC_NAME=PC2
```

## How It Works

### Configuration Module

The system uses a [config.py](config.py) module that:
1. Loads variables from your `.env` file
2. Provides them as Python variables throughout the codebase
3. Creates output directories automatically if they don't exist
4. Validates that critical paths are set

### Updated Files

The following files now use environment variables instead of hardcoded paths:

1. **[sp_corporate_score.py](sp_corporate_score.py)** - Uses `config.PD_MAP_PATH` for PD calibration map
2. **[extract_excel_structure.py](extract_excel_structure.py)** - Uses `config.EXCEL_INPUT_PATH` and `config.ANALYSIS_CONFIG_DIR`
3. **[workflow_manager.py](workflow_manager.py)** - Uses `config.OUTPUT_DIR`, `config.RUNS_DIR`, `config.AUDIT_DIR`
4. **[model_analysis.py](model_analysis.py)** - Uses `config.ANALYSIS_CONFIG_DIR`
5. **[run_sp_corporate.py](run_sp_corporate.py)** - Uses `config.DEFAULT_INPUT_CSV` and `config.DEFAULT_OUTPUT_CSV`

## Validation

You can validate your configuration by running:

```python
import config
config.validate_config()
```

This will:
- Check that critical paths are set
- Verify that files exist
- Create output directories if needed
- Show helpful error messages if something is wrong

## Switching Between PCs

When moving between PCs:

1. **Option A: Separate .env files**
   - Keep `.env.pc1` and `.env.pc2` files
   - Copy the appropriate one: `copy .env.pc1 .env` or `copy .env.pc2 .env`

2. **Option B: Edit .env on each PC**
   - Each PC has its own `.env` file (not synced)
   - Update paths once per PC

3. **Option C: Use PC_NAME to track**
   - Set `PC_NAME=PC1` or `PC_NAME=PC2` in your `.env`
   - Helps you remember which PC configuration you're using

## Environment Variables Reference

| Variable | Description | Required | Default |
|----------|-------------|----------|---------|
| `PROJECT_ROOT` | Base project directory | No | Current directory |
| `OUTPUT_DIR` | Output directory for all files | No | `{PROJECT_ROOT}/output` |
| `EXCEL_INPUT_PATH` | Excel file with SP results | **Yes** | None |
| `PD_MAP_PATH` | PD Calibration Map CSV | **Yes** | None |
| `ANALYSIS_CONFIG_DIR` | Analysis config output | No | `{OUTPUT_DIR}/analysis_config` |
| `MODEL_REGISTRY_DIR` | Model registry storage | No | `{OUTPUT_DIR}/model_registry` |
| `RUNS_DIR` | Workflow run artifacts | No | `{OUTPUT_DIR}/runs` |
| `AUDIT_DIR` | Audit trail logs | No | `{OUTPUT_DIR}/audit` |
| `DEFAULT_INPUT_CSV` | Default input CSV name | No | `RATING_INPUT.CSV` |
| `DEFAULT_OUTPUT_CSV` | Default output CSV name | No | `SP_corporate_results.csv` |
| `RATINGS_LOOKUP_PATH` | Optional ratings lookup | No | Empty |
| `SCORING_SCRIPT_PATH` | Scoring script path | No | `sp_corporate_score.py` |
| `PC_NAME` | PC identifier | No | `Unknown` |

## Troubleshooting

### Error: "EXCEL_INPUT_PATH is not set"

**Solution:** Open your `.env` file and add the `EXCEL_INPUT_PATH` variable with the full path to your Excel file.

### Error: "EXCEL_INPUT_PATH does not exist"

**Solution:** Check that the path in your `.env` file is correct and the file exists at that location.

### Error: "No module named 'dotenv'"

**Solution:** Install python-dotenv: `pip install python-dotenv`

### Changes to .env not taking effect

**Solution:**
1. Make sure you saved the `.env` file
2. Restart your Python kernel/script
3. Check you're editing `.env` (not `.env.example`)

## Best Practices

1. **Never commit `.env` to git** - It contains PC-specific paths and is already in `.gitignore`
2. **Keep `.env.example` updated** - If you add new paths, update the example file
3. **Use absolute paths** - Full paths like `C:\Users\...` work best
4. **Test on new PC** - Run `config.validate_config()` to verify setup
5. **Document custom variables** - If you add new environment variables, document them here

## Version Control

The `.gitignore` file is configured to:
- **Ignore:** `.env` (your PC-specific configuration)
- **Track:** `.env.example` (template for other users)
- **Track:** `config.py` (the configuration loader)

This ensures that each PC can have its own configuration without conflicts.
