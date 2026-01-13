# ===============================================================================================================
# 📘 SP Corporate Rating Calculator (Local Jupyter Notebook)
# VBA -> Python (auditable, with calibration)
# Reconciled to Large Corporate Proto-Type (With Calibration)HE_Fixed_completeOutput.xlsm
# ===============================================================================================================

import pandas as pd
import numpy as np
import os
from dataclasses import dataclass

# Try to import config for environment paths, fallback to None if not available
try:
    import config
except ImportError:
    config = None


# ---------------------------------------------------------------------------------------------------------------
# Calibration (Excel: =EXP($C$93 + $C$94*x + $C$95*x^2))
# ---------------------------------------------------------------------------------------------------------------
CALIB_A = -10.0352  # Excel C93
CALIB_B = 0.8165    # Excel C94
CALIB_C = 0.0082    # Excel C95

def coerce_numeric(series: pd.Series) -> pd.Series:
    """Convert a Series to numeric, stripping common formatting first."""
    return pd.to_numeric(
        series.astype(str)
              .str.replace("\u00a0", " ", regex=False)  # non-breaking space
              .str.replace(",", "", regex=False)
              .str.replace("$", "", regex=False)
              .str.strip(),
        errors="coerce"
    )

def safe_float(x, default=np.nan) -> float:
    """Parse a single value into float safely (handles strings with commas, blanks, etc.)."""
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return default
    try:
        s = str(x).replace("\u00a0", " ").replace(",", "").replace("$", "").strip()
        if s == "" or s.upper() == "NULL":
            return default
        return float(s)
    except Exception:
        return default

def deduplicate_data(df: pd.DataFrame, verbose: bool = True) -> pd.DataFrame:
    """
    Remove duplicate records from the input data.

    Deduplication strategy:
    1. Identifies duplicates based on MoodysID + RptDate
    2. Prefers final ratings over provisional ratings (those starting with "(P)")
    3. If both are final or both are provisional, keeps the first occurrence

    Args:
        df: Input DataFrame
        verbose: If True, prints deduplication statistics

    Returns:
        Deduplicated DataFrame
    """
    initial_count = len(df)

    # Check if required columns exist
    if 'MoodysID' not in df.columns or 'RptDate' not in df.columns:
        if verbose:
            print("⚠️ WARNING: Cannot deduplicate - MoodysID or RptDate column missing")
        return df

    # Identify provisional ratings (start with "(P)")
    if 'Client Rating' in df.columns:
        df['_is_provisional'] = df['Client Rating'].astype(str).str.startswith('(P)', na=False)
        # Sort so final ratings (False) come before provisional (True)
        df = df.sort_values(['MoodysID', 'RptDate', '_is_provisional'])
    else:
        # If no Client Rating column, just sort by MoodysID and RptDate
        df = df.sort_values(['MoodysID', 'RptDate'])

    # Remove duplicates, keeping first occurrence (which will be final rating if both exist)
    df_dedup = df.drop_duplicates(subset=['MoodysID', 'RptDate'], keep='first')

    # Remove temporary column
    if '_is_provisional' in df_dedup.columns:
        df_dedup = df_dedup.drop('_is_provisional', axis=1)

    # Reset index
    df_dedup = df_dedup.reset_index(drop=True)

    final_count = len(df_dedup)
    duplicates_removed = initial_count - final_count

    if verbose and duplicates_removed > 0:
        print(f"📊 Deduplication Summary:")
        print(f"   Initial records: {initial_count:,}")
        print(f"   Duplicates removed: {duplicates_removed:,}")
        print(f"   Final records: {final_count:,}")
        print(f"   Retention rate: {final_count/initial_count*100:.1f}%")
    elif verbose:
        print(f"✅ No duplicates found - {final_count:,} unique records")

    return df_dedup


def calibrate_exp_quadratic(x: float, a: float = CALIB_A, b: float = CALIB_B, c: float = CALIB_C) -> float:
    """Return EXP(a + b*x + c*x^2)."""
    return float(np.exp(a + b*x + c*(x**2)))


# ---------------------------------------------------------------------------------------------------------
# RN Mapping Table (from VBA logic)
# ---------------------------------------------------------------------------------------------------------
cscore_bins = [1, 1.5, 2, 2.5, 3, 3.5, 4, 4.5, 5, 5.5, 6, 6.5, 7, 7.5, 8, 8.5, 9, 9.5, 10]
fin_bins    = [1, 1.5, 2, 2.5, 3, 3.5, 4, 4.5, 5, 5.5, 6, 6.5, 7, 7.5, 8, 8.5, 9, 9.5, 10]

rn_data = {
    1:   [1,1,1,1.5,2,2.5,4,4.5,5,5.5,6,6.5,7,7.5,8,8.5,9,9.5,10],
    1.5: [1,1,1.5,2,2.5,3,4,4.5,5,5.5,6,6.5,7,7.5,8,8.5,9,9.5,10],
    2:   [1,1.5,1.5,2,2.5,3,4,4.5,5,5.5,6,6.5,7,7.5,8,8.5,9,9.5,10],
    2.5: [1.5,2,2,2.5,3,3.5,4.5,5,5.5,5.5,6,6.5,7,7.5,8,8.5,9,9.5,10],
    3:   [2,2,2.5,2.5,3,3.5,4.5,5,5.5,5.5,6,6.5,7,7.5,8,8.5,9,9.5,10],
    3.5: [2.5,2.5,2.5,3,3.5,4,5,5.5,5.5,5.5,6,6.5,7,7.5,8,8.5,9,9.5,10],
    4:   [2.5,3,3,3.5,4,4.5,5,5.5,5.5,5.5,6,6.5,7,7.5,8,8.5,9,9.5,10],
    4.5: [3,3.5,3.5,4,4.5,5,5.5,6,6,6,6.5,6.5,7,7.5,8,8.5,9,9.5,10],
    5:   [3,3.5,3.5,4,4.5,5,5.5,6,6,6,6.5,6.5,7,7.5,8,8.5,9,9.5,10],
    5.5: [3.5,4,4,4.5,5,5.5,6,6.5,6.5,6.5,7,7,7.5,8,8,8.5,9,9.5,10],
    6:   [4,4.5,5,5,5.5,6,6.5,7,7,7,7,7,7.5,8,8,8.5,9,9.5,10],
    6.5: [4.5,5,5,5.5,6,6,6.5,7,7,7,7,7,7.5,8,8,8.5,9,9.5,10],
    7:   [5,5.5,5.5,6,6.5,6.5,7,7.5,7.5,7.5,7.5,7.5,7.5,8,8,8.5,9,9.5,10],
    7.5: [5.5,6,6,6.5,7,7,7.5,8,8,8,8,8,8,8,8.5,8.5,9,9.5,10],
    8:   [6,6.5,6.5,7,7.5,7.5,8,8.5,8.5,8.5,8.5,8.5,8.5,8.5,8.5,9,9,9.5,10],
    8.5: [6.5,7,7,7.5,8,8,8.5,9,9,9,9,9,9,9,9,9,9.5,9.5,10],
    9:   [7,7.5,7.5,8,8.5,8.5,9,9.5,9.5,9.5,9.5,9.5,9.5,9.5,9.5,9.5,9.5,10,10],
    9.5: [7.5,8,8,8.5,9,9,9.5,10,10,10,10,10,10,10,10,10,10,10,10],
    10:  [7.5,8.5,8.5,9,9.5,9.5,10,10,10,10,10,10,10,10,10,10,10,10,10],
}

rn_table = pd.DataFrame(rn_data, index=fin_bins)
rn_table.index.name = "FinancialRisk"
rn_table.columns.name = "CountryScoreBin"

def rn_lookup_by_country(country_score: float, financial_risk: float):
    """Lookup RN value and return (rn_value, country_bin, fin_bin)."""
    country_bin = min([b for b in cscore_bins if country_score <= b], default=10)
    fin_bin = np.ceil(financial_risk * 2) / 2.0
    if fin_bin > max(fin_bins):
        fin_bin = max(fin_bins)
    rn_value = rn_table.at[fin_bin, country_bin]
    return rn_value, country_bin, fin_bin


def rn_map(country_score: float, financial_risk: float) -> float:
    val, _, _ = rn_lookup_by_country(country_score, financial_risk)
    return val


# ---------------------------------------------------------------------------------------------------------------------
# Weights (CPG scenarios)
# ---------------------------------------------------------------------------------------------------------------------
@dataclass
class Weights:
    CICRA_Weight: float
    competitivePositionAssessment_Weight: float
    competitiveAdvantage_Weight: float
    Scale_Weight: float
    operatingEfficiency_Weight: float
    totalEquities_Weight: float
    revenues_Weight: float
    ReturnOnCapital_Weight: float
    EBITDAMargin_Weight: float
    ffoDebt_Weight: float
    debtToEBITDA_Weight: float
    ebitdaInterest_Weight: float
    totalDebtToEquity_Weight: float

def _norm_cpg(cpg: str) -> str:
    if cpg is None:
        return "multiple sectors"
    s = cpg.strip().lower()
    s = s.replace("-", " ").replace("_", " ").replace("&", "and")
    s = " ".join(s.split())
    return s

def weights_for_cpg(cpg: str) -> Weights:
    key = _norm_cpg(cpg)
    B_CICRA = 0.3
    B_CPA   = 0.7

    MULTI          = "multiple sectors"
    SERVICES       = "services and product focus"
    PRODUCT_SCALE  = "product focus / scale driven"
    CAPITAL_ASSET  = "capital or asset focus"
    COMMOD_COST    = "commodity focus / cost driven"
    COMMOD_SCALE   = "commodity focus / scale driven"
    NAT_UTIL       = "national industries and utilities"
    RE_INVEST      = "real estate investment"

    table = {
        MULTI: Weights(B_CICRA, B_CPA, 0.3, 0.4, 0.3, 0.65, 0.35, 0.4, 0.6, 0.3, 0.3, 0.3, 0.1),
        SERVICES: Weights(B_CICRA, B_CPA, 0.45, 0.3, 0.25, 0.35, 0.65, 0.7, 0.3, 0.3, 0.25, 0.35, 0.1),
        PRODUCT_SCALE: Weights(B_CICRA, B_CPA, 0.35, 0.5, 0.15, 0.65, 0.35, 0.55, 0.45, 0.25, 0.3, 0.35, 0.1),
        CAPITAL_ASSET: Weights(B_CICRA, B_CPA, 0.3, 0.3, 0.4, 0.65, 0.35, 0.6, 0.4, 0.3, 0.15, 0.35, 0.2),
        COMMOD_COST: Weights(B_CICRA, B_CPA, 0.15, 0.35, 0.5, 0.35, 0.65, 0.55, 0.45, 0.3, 0.35, 0.25, 0.1),
        COMMOD_SCALE: Weights(B_CICRA, B_CPA, 0.1, 0.55, 0.35, 0.65, 0.35, 1.0, 0.0, 0.25, 0.3, 0.35, 0.1),
        NAT_UTIL: Weights(B_CICRA, B_CPA, 0.6, 0.2, 0.2, 0.35, 0.65, 0.0, 1.0, 0.3, 0.25, 0.25, 0.2),
        RE_INVEST: Weights(B_CICRA, B_CPA, 0.45, 0.45, 0.1, 0.65, 0.35, 0.0, 1.0, 0.25, 0.35, 0.3, 0.1),
    }

    aliases = {
        "services & product focus": SERVICES,
        "product focus scale driven": PRODUCT_SCALE,
        "product focus/scale driven": PRODUCT_SCALE,
        "capital asset focus": CAPITAL_ASSET,
        "commodity focus cost driven": COMMOD_COST,
        "commodity focus/ cost driven": COMMOD_COST,
        "commodity focus scale driven": COMMOD_SCALE,
        "commodity focus/scale driven": COMMOD_SCALE,
        "national industries & utilities": NAT_UTIL,
        "real estate investment trust": RE_INVEST,
        "reit": RE_INVEST,
        "multi sector": MULTI,
        "multiple sector": MULTI,
    }

    if key not in table:
        key = aliases.get(key, MULTI)

    return table[key]


# ---------------------------------------------------------------------------------------------------------------------------
# Rating lookup
# ---------------------------------------------------------------------------------------------------------------------------
def rating_search(score: float, lower, upper, rating):
    for lo, up, ra in zip(lower, upper, rating):
        if score > lo and score <= up:
            return ra
    return None

# -----------------------------
# PD → Rating mapping
# -----------------------------
# Load path from environment configuration
if config:
    pd_map_path = config.PD_MAP_PATH
else:
    # Fallback path if config is not available
    pd_map_path = r"C:\Users\APR\OneDrive - Anchor Point Risk (Pty) Ltd\Desktop\LARGE CORPORATE VALIDATION\COLAB BUILD\100. PYTHON OUTPUT FROM DATABASE\2. LOOKUP FILES\PD Calibration Map.csv"

def _standardize_pd_map_columns(df: pd.DataFrame) -> pd.DataFrame:
    rename_map = {}
    for col in df.columns:
        c = col.strip().lower()
        if ("lower" in c and "pd" in c) or c in {"lower", "pd lower", "lower pd", "lower_bound", "lower bound", "min pd", "pd min"}:
            rename_map[col] = "PD_Lower"
            continue
        if ("upper" in c and "pd" in c) or c in {"upper", "pd upper", "upper pd", "upper_bound", "upper bound", "max pd", "pd max"}:
            rename_map[col] = "PD_Upper"
            continue
        if ("rating" in c and "class" in c) or c in {"rating class", "risk grade", "grade", "class", "internal rating"}:
            rename_map[col] = "Rating_Class"
            continue
        if ("ecai" in c) or ("external" in c and "rating" in c) or c in {"ecai rating", "external rating", "agency rating"}:
            rename_map[col] = "ECAI_Rating"
            continue

    out = df.rename(columns=rename_map)
    required = ["PD_Lower", "PD_Upper", "Rating_Class", "ECAI_Rating"]
    missing = [c for c in required if c not in out.columns]
    if missing:
        raise ValueError(f"PD mapping file missing columns {missing}. Found: {list(df.columns)}")

    out["PD_Lower"] = pd.to_numeric(out["PD_Lower"], errors="coerce")
    out["PD_Upper"] = pd.to_numeric(out["PD_Upper"], errors="coerce")
    out = out.sort_values(["PD_Lower", "PD_Upper"]).reset_index(drop=True)
    return out

def load_pd_map(path: str) -> pd.DataFrame:
    if not os.path.exists(path):
        raise FileNotFoundError(f"PD mapping file not found: {path}")
    pd_map_raw = pd.read_csv(path)
    return _standardize_pd_map_columns(pd_map_raw)

pd_map = load_pd_map(pd_map_path)

def pd_to_grade(pd_value: float, table: pd.DataFrame = pd_map):
    row = table[(table["PD_Lower"] <= pd_value) & (pd_value < table["PD_Upper"])]
    if row.empty and np.isclose(pd_value, table["PD_Upper"].iloc[-1], atol=1e-15):
        row = table.tail(1)
    if row.empty:
        return {"Rating_Class": None, "ECAI_Rating": None}
    r = row.iloc[0]
    return {"Rating_Class": r["Rating_Class"], "ECAI_Rating": r["ECAI_Rating"]}

# ----------------------------------------------------------------------------------------------------------------------
# Core SP Corporate function Current Model
# ----------------------------------------------------------------------------------------------------------------------
def sp_corporate_score(row: pd.Series, verbose: bool = False) -> dict:
    # --- Extract all input fields ---
    moodys_id = str(row.get("MoodysID", ""))
    rpt_date = str(row.get("RptDate", ""))
    concatenate = str(row.get("Concatenate", ""))
    moodys_legal_name = str(row.get("Moodys_Legal_Name", ""))
    domicile_country_name = str(row.get("Domicile_Country_Name", ""))
    classification_desc = str(row.get("Classification_Desc", ""))
    moodys_industry = str(row.get("Moodys Industry", ""))
    client_rating = str(row.get("Client Rating", ""))
    country_rating = str(row.get("Country Rating", ""))
    country_score = float(row.get("Country Score", 0))
    industry_rating = str(row.get("Industry Rating", ""))
    industry_score = float(row.get("Industry Score", 0))
    cicra = float(row.get("CICRA", 0))
    return_on_capital_ratio = float(row.get("Return on Capital Ratio", 0))
    return_on_capital_pct = float(row.get("Return on Capital (%)", 0))
    ebitda_margin_ratio = float(row.get("EBITDA Margin Ratio", 0))
    ebitda_margin_pct = float(row.get("EBITDA Margin (%)", 0))
    total_equity_input_mil = float(row.get("Total Equity Input (Million $)", 0))
    total_equity_mil = float(row.get("Total Equity (Million $)", 0))
    revenues_input_mil = float(row.get("Revenues Input (Million $)", 0))
    revenues_mil = float(row.get("Revenues (Million $)", 0))
    ffo_to_debt_ratio = float(row.get("FFO to Debt Ratio", 0))
    ffo_to_debt_pct = float(row.get("FFO to Debt (%)", 0))
    debt_to_ebitda_ratio = float(row.get("Debt to EBITDA Ratio", 0))
    debt_to_ebitda_x = float(row.get("Debt to EBITDA (x)", 0))
    total_debt_to_equity_ratio = float(row.get("Total Debt to Total Debt plus Total Equity Ratio", 0))
    total_debt_to_equity_pct = float(row.get("Total Debt to Total Debt plus Total Equity (%)", 0))
    ebitda_interest_coverage_ratio = float(row.get("EBITDA Interest Coverage Ratio", 0))
    ebitda_interest_coverage_x = float(row.get("EBITDA Interest Coverage (x)", 0))
    competitive_advantage = float(row.get("Competitive Advantage", 0))
    diversification = float(row.get("Diversification", 0.0))
    operating_efficiency = float(row.get("Operating Efficiency", 0))
    cpg = str(row.get("CPG", "Multiple Sectors"))
    segment = str(row.get("Segment", ""))
    model = str(row.get("Model", ""))

    
   
    calib_a = float(row.get("Calib_A", CALIB_A))
    calib_b = float(row.get("Calib_B", CALIB_B))
    calib_c = float(row.get("Calib_C", CALIB_C))

    w = weights_for_cpg(cpg)

    # --- Business risk calculation ---
    ca_comp   = competitive_advantage * w.competitiveAdvantage_Weight
    scale_raw = total_equity_mil * w.totalEquities_Weight + revenues_mil * w.revenues_Weight
    scale_avg = np.mean([diversification, scale_raw])
    scale_comp = scale_avg * w.Scale_Weight
    oe_comp   = operating_efficiency * w.operatingEfficiency_Weight
    preliminary = ca_comp + scale_comp + oe_comp

    roc_comp     = return_on_capital_pct * w.ReturnOnCapital_Weight
    ebitda_comp  = ebitda_margin_pct * w.EBITDAMargin_Weight
    profitability = roc_comp + ebitda_comp

    test_profitability = round(preliminary, 0) - round(profitability, 0)
    if test_profitability >= 2:
        comp_pos = preliminary - 1
    elif test_profitability < -2.5:
        comp_pos = preliminary + 1.5
    else:
        comp_pos = preliminary

    cicra_part   = cicra * w.CICRA_Weight
    cpa_part     = comp_pos * w.competitivePositionAssessment_Weight
    business_risk = cicra_part + cpa_part

    # --- Financial risk calculation ---
    ffo_comp         = ffo_to_debt_pct * w.ffoDebt_Weight
    debt_ebitda_comp = debt_to_ebitda_x * w.debtToEBITDA_Weight
    intcov_comp      = ebitda_interest_coverage_x * w.ebitdaInterest_Weight
    leverage_comp    = total_debt_to_equity_pct * w.totalDebtToEquity_Weight
    financial_risk   = ffo_comp + debt_ebitda_comp + intcov_comp + leverage_comp

    if verbose:
        print(f"\n========== MoodysID: {moodys_id} | CPG: {cpg} ==========")
        print(f"Business Risk (pre-RN): {business_risk:.4f} | Financial Risk (pre-RN): {financial_risk:.4f}")

    # --- RN transformation (for analysis only - NOT used in score calculation) ---
    rn_financial, country_bin, fin_bin = rn_lookup_by_country(country_score, financial_risk)

    # Calculate RN values for all 6 financial factors (for testing/analysis purposes only)
    # Two approaches: Country_RN (using country_score) and CICRA_RN (using cicra)

    # Country_RN: Using country_score for RN lookup (country-adjusted risk normalization)
    country_rn_roc, _, country_roc_bin = rn_lookup_by_country(country_score, return_on_capital_pct)
    country_rn_ebitda_margin, _, country_ebitda_margin_bin = rn_lookup_by_country(country_score, ebitda_margin_pct)
    country_rn_ffo, _, country_ffo_bin = rn_lookup_by_country(country_score, ffo_to_debt_pct)
    country_rn_debt_ebitda, _, country_debt_ebitda_bin = rn_lookup_by_country(country_score, debt_to_ebitda_x)
    country_rn_intcov, _, country_intcov_bin = rn_lookup_by_country(country_score, ebitda_interest_coverage_x)
    country_rn_leverage, _, country_leverage_bin = rn_lookup_by_country(country_score, total_debt_to_equity_pct)

    # CICRA_RN: Using cicra for RN lookup (industry-adjusted risk normalization)
    cicra_rn_roc, _, cicra_roc_bin = rn_lookup_by_country(cicra, return_on_capital_pct)
    cicra_rn_ebitda_margin, _, cicra_ebitda_margin_bin = rn_lookup_by_country(cicra, ebitda_margin_pct)
    cicra_rn_ffo, _, cicra_ffo_bin = rn_lookup_by_country(cicra, ffo_to_debt_pct)
    cicra_rn_debt_ebitda, _, cicra_debt_ebitda_bin = rn_lookup_by_country(cicra, debt_to_ebitda_x)
    cicra_rn_intcov, _, cicra_intcov_bin = rn_lookup_by_country(cicra, ebitda_interest_coverage_x)
    cicra_rn_leverage, _, cicra_leverage_bin = rn_lookup_by_country(cicra, total_debt_to_equity_pct)
    
    # --- Dynamic weight (using RN-transformed financial_risk) ---
    std_business, std_financial = 0.6, 0.4
    factor1, factor2, factor3 = 0.08, 0.12, 0.06
    if business_risk > rn_financial and rn_financial < 6:
        b_weight = std_business + factor1*std_financial*(business_risk - rn_financial)
    elif business_risk > rn_financial and rn_financial >= 6:
        b_weight = std_business
    elif business_risk < rn_financial and rn_financial <= 5.5:
        b_weight = std_business
    elif business_risk < rn_financial and 5.5 < rn_financial < 7:
        b_weight = std_business - (std_financial + factor2*std_financial*(business_risk - rn_financial))
    elif business_risk < rn_financial and rn_financial >= 7:
        b_weight = std_business - (std_financial + factor3*std_financial*(business_risk - rn_financial))
    else:
        b_weight = std_business
    b_weight = max(b_weight, 0.35)

    # --- Scores ---
    score_constrained   = std_business*business_risk + std_financial*rn_financial
    score_unconstrained = b_weight*business_risk + (1 - b_weight)*rn_financial

    SP_Corporate                = score_constrained
    SP_Corporate_Calibrated     = calibrate_exp_quadratic(SP_Corporate, calib_a, calib_b, calib_c)
    SP_Unconstrained_Calibrated = calibrate_exp_quadratic(score_unconstrained, calib_a, calib_b, calib_c)

    if verbose:
        print(f"RN Financial: {rn_financial:.4f} | Business Weight: {b_weight:.4f}")
        print(f"SP_Corporate (raw): {SP_Corporate:.4f} | Calibrated PD: {SP_Corporate_Calibrated:.6f}")

    return {
        # Input parameters
        "MoodysID": moodys_id,
        "RptDate": rpt_date,
        "Concatenate": concatenate,
        "Moodys_Legal_Name": moodys_legal_name,
        "Domicile_Country_Name": domicile_country_name,
        "Classification_Desc": classification_desc,
        "Moodys Industry": moodys_industry,
        "Client Rating": client_rating,
        "Country Rating": country_rating,
        "Country Score": country_score,
        "Industry Rating": industry_rating,
        "Industry Score": industry_score,
        "CICRA": cicra,
        "Return on Capital Ratio": return_on_capital_ratio,
        "Return on Capital (%)": return_on_capital_pct,
        "EBITDA Margin Ratio": ebitda_margin_ratio,
        "EBITDA Margin (%)": ebitda_margin_pct,
        "Total Equity Input (Million $)": total_equity_input_mil,
        "Total Equity (Million $)": total_equity_mil,
        "Revenues Input (Million $)": revenues_input_mil,
        "Revenues (Million $)": revenues_mil,
        "FFO to Debt Ratio": ffo_to_debt_ratio,
        "FFO to Debt (%)": ffo_to_debt_pct,
        "Debt to EBITDA Ratio": debt_to_ebitda_ratio,
        "Debt to EBITDA (x)": debt_to_ebitda_x,
        "Total Debt to Total Debt plus Total Equity Ratio": total_debt_to_equity_ratio,
        "Total Debt to Total Debt plus Total Equity (%)": total_debt_to_equity_pct,
        "EBITDA Interest Coverage Ratio": ebitda_interest_coverage_ratio,
        "EBITDA Interest Coverage (x)": ebitda_interest_coverage_x,
        "Competitive Advantage": competitive_advantage,
        "Diversification": diversification,
        "Operating Efficiency": operating_efficiency,
        "CPG": cpg,
        "Segment": segment,
        "Model": model,
        "Calib_A": calib_a,
        "Calib_B": calib_b,
        "Calib_C": calib_c,

        # Calculated metrics
        "Preliminary": preliminary,
        "Profitability": profitability,
        "Comp_Pos": comp_pos,
        "BusinessRiskAssessment": business_risk,
        "FinancialRiskAssessment": financial_risk,
        "RN_FinancialRiskAssessment": rn_financial,
        
        # Country_RN: RN-transformed factors using country_score
        "Country_RN_ROC": country_rn_roc,
        "Country_RN_EBITDA_Margin": country_rn_ebitda_margin,
        "Country_RN_FFO": country_rn_ffo,
        "Country_RN_DebtEBITDA": country_rn_debt_ebitda,
        "Country_RN_IntCov": country_rn_intcov,
        "Country_RN_Leverage": country_rn_leverage,
        "Country_ROC_Bin": country_roc_bin,
        "Country_EBITDA_Margin_Bin": country_ebitda_margin_bin,
        "Country_FFO_Bin": country_ffo_bin,
        "Country_DebtEBITDA_Bin": country_debt_ebitda_bin,
        "Country_IntCov_Bin": country_intcov_bin,
        "Country_Leverage_Bin": country_leverage_bin,

        # CICRA_RN: RN-transformed factors using cicra
        "CICRA_RN_ROC": cicra_rn_roc,
        "CICRA_RN_EBITDA_Margin": cicra_rn_ebitda_margin,
        "CICRA_RN_FFO": cicra_rn_ffo,
        "CICRA_RN_DebtEBITDA": cicra_rn_debt_ebitda,
        "CICRA_RN_IntCov": cicra_rn_intcov,
        "CICRA_RN_Leverage": cicra_rn_leverage,
        "CICRA_ROC_Bin": cicra_roc_bin,
        "CICRA_EBITDA_Margin_Bin": cicra_ebitda_margin_bin,
        "CICRA_FFO_Bin": cicra_ffo_bin,
        "CICRA_DebtEBITDA_Bin": cicra_debt_ebitda_bin,
        "CICRA_IntCov_Bin": cicra_intcov_bin,
        "CICRA_Leverage_Bin": cicra_leverage_bin,
        
        "Business_Weight": b_weight,
        "SP_Corporate": SP_Corporate,
        "SP_Score_Constrained": SP_Corporate,
        "SP_Score_Unconstrained": score_unconstrained,
        "SP_Corporate_Calibrated": SP_Corporate_Calibrated,
        "SP_Unconstrained_Calibrated": SP_Unconstrained_Calibrated,
        
        "W_CICRA": w.CICRA_Weight, "W_CPA": w.competitivePositionAssessment_Weight,
        "W_CA": w.competitiveAdvantage_Weight, "W_Scale": w.Scale_Weight, "W_OE": w.operatingEfficiency_Weight,
        "W_TE": w.totalEquities_Weight, "W_Rev": w.revenues_Weight,
        "W_ROC": w.ReturnOnCapital_Weight, "W_EBITDA": w.EBITDAMargin_Weight,
        "W_FFO": w.ffoDebt_Weight, "W_DebtEBITDA": w.debtToEBITDA_Weight,
        "W_IntCov": w.ebitdaInterest_Weight, "W_DebtEquity": w.totalDebtToEquity_Weight,
        "Static_W_Business": 0.6, "Static_W_Financial": 0.4,
        "Dyn_Factor1": 0.08, "Dyn_Factor2": 0.12, "Dyn_Factor3": 0.06,
        "Country_Bin": country_bin, "Fin_Bin": fin_bin,
    }

# -------------------------------------------------------------------------------------------
# Run the model
# -------------------------------------------------------------------------------------------
if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("Usage: python run_sp_corporate.py <input_path> <ratings_path> <output_path>")
        sys.exit(1)

    input_path = sys.argv[1]
    ratings_path = sys.argv[2]
    output_path = sys.argv[3]
    
    # Read CSVs as strings first (prevents mixed-type inference issues)
    df = pd.read_csv(input_path, dtype=str)
    ratings = pd.read_csv(ratings_path, dtype=str)

    # --- Deduplicate data first (before numeric conversion) ---
    print("\n🔍 Checking for duplicate records...")
    df = deduplicate_data(df, verbose=True)
    print()

    # --- Coerce numeric columns in input df (RATING_INPUT.CSV) ---
    input_numeric_cols = [
        "Country Score", "Industry Score", "CICRA",
        "Return on Capital Ratio", "Return on Capital (%)",
        "EBITDA Margin Ratio", "EBITDA Margin (%)",
        "Total Equity Input (Million $)", "Total Equity (Million $)",
        "Revenues Input (Million $)", "Revenues (Million $)",
        "FFO to Debt Ratio", "FFO to Debt (%)",
        "Debt to EBITDA Ratio", "Debt to EBITDA (x)",
        "Total Debt to Total Debt plus Total Equity Ratio",
        "Total Debt to Total Debt plus Total Equity (%)",
        "EBITDA Interest Coverage Ratio", "EBITDA Interest Coverage (x)",
        "Competitive Advantage", "Diversification", "Operating Efficiency",
        "Calib_A", "Calib_B", "Calib_C",
    ]

    for c in input_numeric_cols:
        if c in df.columns:
            df[c] = coerce_numeric(df[c])

    # --- Coerce numeric columns in ratings lookup ---
    for c in ["Lower", "Upper"]:
        if c in ratings.columns:
            ratings[c] = coerce_numeric(ratings[c])

    print(f"✅ Loaded {len(df)} records from RATING_INPUT.CSV")
    print(f"✅ Loaded {len(ratings)} rating bands from ratings_lookup_template.csv")

    results = []
    for _, row in df.iterrows():
        res = sp_corporate_score(row, verbose=False)  # set True for detailed prints

        # Raw ratings
        res["SP_Rating_Constrained_Raw"] = rating_search(
            res["SP_Corporate"], ratings["Lower"], ratings["Upper"], ratings["Rating"]
        )
        res["SP_Rating_Unconstrained_Raw"] = rating_search(
            res["SP_Score_Unconstrained"], ratings["Lower"], ratings["Upper"], ratings["Rating"]
        )

        # Map calibrated PD to Rating Class & ECAI
        pd_val = float(res.get("SP_Corporate_Calibrated", np.nan))
        pd_grade = pd_to_grade(pd_val)
        res["Rating_Class_from_PD"] = pd_grade["Rating_Class"]
        res["ECAI_from_PD"] = pd_grade["ECAI_Rating"]

        results.append(res)

    out_df = pd.DataFrame(results)

    # -----------------------------
    # Force numeric columns to proper float64 dtype (prevents text export)
    # -----------------------------
    calculated_numeric_cols = [
        "Profitability", "Comp_Pos", "BusinessRiskAssessment",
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
        # Core outputs
        "Business_Weight", "SP_Corporate", "SP_Score_Constrained", "SP_Score_Unconstrained",
        "SP_Corporate_Calibrated", "SP_Unconstrained_Calibrated",
        # Input metrics
        "Country Score", "Industry Score", "CICRA",
        "Return on Capital Ratio", "Return on Capital (%)",
        "EBITDA Margin Ratio", "EBITDA Margin (%)",
        "Total Equity Input (Million $)", "Total Equity (Million $)",
        "Revenues Input (Million $)", "Revenues (Million $)",
        "FFO to Debt Ratio", "FFO to Debt (%)",
        "Debt to EBITDA Ratio", "Debt to EBITDA (x)",
        "Total Debt to Total Debt plus Total Equity Ratio",
        "Total Debt to Total Debt plus Total Equity (%)",
        "EBITDA Interest Coverage Ratio", "EBITDA Interest Coverage (x)",
        "Competitive Advantage", "Diversification", "Operating Efficiency",
        # Weights
        "W_CICRA", "W_CPA", "W_CA", "W_Scale", "W_OE",
        "W_TE", "W_Rev", "W_ROC", "W_EBITDA",
        "W_FFO", "W_DebtEBITDA", "W_IntCov", "W_DebtEquity",
        # Static weights and dynamic factors
        "Static_W_Business", "Static_W_Financial",
        "Dyn_Factor1", "Dyn_Factor2", "Dyn_Factor3",
        # Calibration and other
        "Calib_A", "Calib_B", "Calib_C", "Preliminary",
        "Country_Bin", "Fin_Bin",
    ]

    for c in calculated_numeric_cols:
        if c in out_df.columns:
            out_df[c] = pd.to_numeric(out_df[c], errors="coerce")

    print(f"✅ Coerced {len([c for c in calculated_numeric_cols if c in out_df.columns])} numeric columns to float64")

    # Save results with controlled float formatting
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    out_df.to_csv(output_path, index=False, encoding="utf-8-sig", float_format="%.10f")

    print(f"✅ Results saved to:\n{output_path}")
    print(f"Rows: {out_df.shape[0]} | Columns: {out_df.shape[1]}")
    out_df.head()