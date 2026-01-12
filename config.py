"""
Configuration loader for the Rating Model System.
Loads environment variables from .env file and provides them as Python variables.
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
# This looks for .env in the current directory or parent directories
load_dotenv()

# =============================================================================
# CRITICAL PATHS
# =============================================================================

PROJECT_ROOT = os.getenv('PROJECT_ROOT', os.path.dirname(os.path.abspath(__file__)))
OUTPUT_DIR = os.getenv('OUTPUT_DIR', os.path.join(PROJECT_ROOT, 'output'))
EXCEL_INPUT_PATH = os.getenv('EXCEL_INPUT_PATH', '')
PD_MAP_PATH = os.getenv('PD_MAP_PATH', '')

# =============================================================================
# OPTIONAL PATHS WITH DEFAULTS
# =============================================================================

ANALYSIS_CONFIG_DIR = os.getenv('ANALYSIS_CONFIG_DIR', os.path.join(OUTPUT_DIR, 'analysis_config'))
MODEL_REGISTRY_DIR = os.getenv('MODEL_REGISTRY_DIR', os.path.join(OUTPUT_DIR, 'model_registry'))
RUNS_DIR = os.getenv('RUNS_DIR', os.path.join(OUTPUT_DIR, 'runs'))
AUDIT_DIR = os.getenv('AUDIT_DIR', os.path.join(OUTPUT_DIR, 'audit'))

# =============================================================================
# DATA INPUT FILES
# =============================================================================

DEFAULT_INPUT_CSV = os.getenv('DEFAULT_INPUT_CSV', 'RATING_INPUT.CSV')
DEFAULT_OUTPUT_CSV = os.getenv('DEFAULT_OUTPUT_CSV', 'SP_corporate_results.csv')
RATINGS_LOOKUP_PATH = os.getenv('RATINGS_LOOKUP_PATH', '')
SCORING_SCRIPT_PATH = os.getenv('SCORING_SCRIPT_PATH', 'sp_corporate_score.py')

# =============================================================================
# PC IDENTIFICATION
# =============================================================================

PC_NAME = os.getenv('PC_NAME', 'Unknown')

# =============================================================================
# VALIDATION
# =============================================================================

def validate_config():
    """
    Validates that critical paths are set and exist.
    Raises ValueError if critical configuration is missing.
    """
    errors = []

    # Check critical paths are set
    if not EXCEL_INPUT_PATH:
        errors.append("EXCEL_INPUT_PATH is not set in .env file")
    elif not os.path.exists(EXCEL_INPUT_PATH):
        errors.append(f"EXCEL_INPUT_PATH does not exist: {EXCEL_INPUT_PATH}")

    if not PD_MAP_PATH:
        errors.append("PD_MAP_PATH is not set in .env file")
    elif not os.path.exists(PD_MAP_PATH):
        errors.append(f"PD_MAP_PATH does not exist: {PD_MAP_PATH}")

    # Create output directories if they don't exist
    for dir_path in [OUTPUT_DIR, ANALYSIS_CONFIG_DIR, MODEL_REGISTRY_DIR, RUNS_DIR, AUDIT_DIR]:
        if dir_path:
            os.makedirs(dir_path, exist_ok=True)

    if errors:
        raise ValueError(
            "Configuration validation failed:\n" + "\n".join(f"  - {e}" for e in errors) +
            "\n\nPlease check your .env file and update the paths for your PC."
        )

    return True

def get_config_summary():
    """Returns a summary of current configuration for logging/debugging."""
    return {
        'PC_NAME': PC_NAME,
        'PROJECT_ROOT': PROJECT_ROOT,
        'OUTPUT_DIR': OUTPUT_DIR,
        'EXCEL_INPUT_PATH': EXCEL_INPUT_PATH,
        'PD_MAP_PATH': PD_MAP_PATH,
        'ANALYSIS_CONFIG_DIR': ANALYSIS_CONFIG_DIR,
        'MODEL_REGISTRY_DIR': MODEL_REGISTRY_DIR,
        'RUNS_DIR': RUNS_DIR,
        'AUDIT_DIR': AUDIT_DIR,
    }

# Optional: Validate configuration on import (comment out if you prefer manual validation)
# validate_config()
