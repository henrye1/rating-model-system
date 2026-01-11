# ===============================================================================================================
# 📘 SP Corporate Rating Calculator - CHALLENGER MODEL 3
# Apply RN transformation to ALL 6 individual financial factors (including profitability ratios)
# Challenger model v3 apply RN transformation to all financial ratios
# ===============================================================================================================

import pandas as pd
import numpy as np
import os
import sys
from dataclasses import dataclass

# -----------------------------
# Calibration (Excel: =EXP($C$93 + $C$94*x + $C$95*x^2))
# -----------------------------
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


def calibrate_exp_quadratic(x: float, a: float = CALIB_A, b: float = CALIB_B, c: float = CALIB_C) -> float:
    """Return EXP(a + b*x + c*x^2)."""
    return float(np.exp(a + b*x + c*(x**2)))


# -----------------------------
# RN Mapping Table (from VBA logic)
# -----------------------------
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


# -----------------------------
# Weights (CPG scenarios)
# -----------------------------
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


# -----------------------------
# Rating lookup
# -----------------------------
def rating_search(score: float, lower, upper, rating):
    for lo, up, ra in zip(lower, upper, rating):
        if score > lo and score <= up:
            return ra
    return None

# -----------------------------
# PD → Rating mapping
# -----------------------------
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

# -----------------------------
# Core SP Corporate function - CHALLENGER MODEL 3
# -----------------------------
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
    country_score = safe_float(row.get("Country Score"), default=0.0)
    industry_rating = str(row.get("Industry Rating", ""))
    industry_score = safe_float(row.get("Industry Score"), default=0.0)
    cicra = safe_float(row.get("CICRA"), default=0.0)
    
    return_on_capital_ratio = safe_float(row.get("Return on Capital Ratio"), default=0.0)
    return_on_capital_pct = safe_float(row.get("Return on Capital (%)"), default=0.0)
    ebitda_margin_ratio = safe_float(row.get("EBITDA Margin Ratio"), default=0.0)
    ebitda_margin_pct = safe_float(row.get("EBITDA Margin (%)"), default=0.0)
    total_equity_input_mil = safe_float(row.get("Total Equity Input (Million $)"), default=0.0)
    total_equity_mil = safe_float(row.get("Total Equity (Million $)"), default=0.0)
    revenues_input_mil = safe_float(row.get("Revenues Input (Million $)"), default=0.0)
    revenues_mil = safe_float(row.get("Revenues (Million $)"), default=0.0)
    
    ffo_to_debt_ratio = safe_float(row.get("FFO to Debt Ratio"), default=0.0)
    ffo_to_debt_pct = safe_float(row.get("FFO to Debt (%)"), default=0.0)
    debt_to_ebitda_ratio = safe_float(row.get("Debt to EBITDA Ratio"), default=0.0)
    debt_to_ebitda_x = safe_float(row.get("Debt to EBITDA (x)"), default=0.0)
    total_debt_to_equity_ratio = safe_float(row.get("Total Debt to Total Debt plus Total Equity Ratio"), default=0.0)
    total_debt_to_equity_pct = safe_float(row.get("Total Debt to Total Debt plus Total Equity (%)"), default=0.0)
    ebitda_interest_coverage_ratio = safe_float(row.get("EBITDA Interest Coverage Ratio"), default=0.0)
    ebitda_interest_coverage_x = safe_float(row.get("EBITDA Interest Coverage (x)"), default=0.0)
    
    competitive_advantage = safe_float(row.get("Competitive Advantage"), default=0.0)
    diversification = safe_float(row.get("Diversification"), default=0.0)
    operating_efficiency = safe_float(row.get("Operating Efficiency"), default=0.0)
    cpg = str(row.get("CPG", "Multiple Sectors"))
    segment = str(row.get("Segment", ""))
    model = str(row.get("Model", ""))

    calib_a = safe_float(row.get("Calib_A"), default=CALIB_A)
    calib_b = safe_float(row.get("Calib_B"), default=CALIB_B)
    calib_c = safe_float(row.get("Calib_C"), default=CALIB_C)

    w = weights_for_cpg(cpg)

    # --- Business risk calculation (unchanged) ---
    ca_comp   = competitive_advantage * w.competitiveAdvantage_Weight
    scale_raw = total_equity_mil * w.totalEquities_Weight + revenues_mil * w.revenues_Weight
    scale_avg = np.mean([diversification, scale_raw])
    scale_comp = scale_avg * w.Scale_Weight
    oe_comp   = operating_efficiency * w.operatingEfficiency_Weight
    preliminary = ca_comp + scale_comp + oe_comp

    # =============================================================================================
    # CHALLENGER MODEL 3: Apply RN transformation to ALL 6 individual financial factors
    # (4 leverage/coverage + 2 profitability)
    # =============================================================================================
    
    # Step 1: Apply RN transformation to profitability ratios
    rn_roc, _, roc_bin = rn_lookup_by_country(cicra, return_on_capital_pct)
    rn_ebitda_margin, _, ebitda_margin_bin = rn_lookup_by_country(cicra, ebitda_margin_pct)
    
    # Step 2: Weight the RN-transformed profitability factors
    roc_comp_rn = rn_roc * w.ReturnOnCapital_Weight
    ebitda_comp_rn = rn_ebitda_margin * w.EBITDAMargin_Weight
    profitability_rn = roc_comp_rn + ebitda_comp_rn
    
    # For comparison: original (non-RN) profitability
    roc_comp = return_on_capital_pct * w.ReturnOnCapital_Weight
    ebitda_comp = ebitda_margin_pct * w.EBITDAMargin_Weight
    profitability_original = roc_comp + ebitda_comp

    # Step 3: Test profitability adjustment (using RN-transformed profitability)
    test_profitability = round(preliminary, 0) - round(profitability_rn, 0)
    if test_profitability >= 2:
        comp_pos = preliminary - 1
    elif test_profitability < -2.5:
        comp_pos = preliminary + 1.5
    else:
        comp_pos = preliminary

    cicra_part   = cicra * w.CICRA_Weight
    cpa_part     = comp_pos * w.competitivePositionAssessment_Weight
    business_risk = cicra_part + cpa_part

    # Step 4: Apply RN transformation to leverage/coverage ratios
    rn_ffo, _, ffo_bin = rn_lookup_by_country(cicra, ffo_to_debt_pct)
    rn_debt_ebitda, _, debt_ebitda_bin = rn_lookup_by_country(cicra, debt_to_ebitda_x)
    rn_intcov, _, intcov_bin = rn_lookup_by_country(cicra, ebitda_interest_coverage_x)
    rn_leverage, _, leverage_bin = rn_lookup_by_country(cicra, total_debt_to_equity_pct)
    
    # Step 5: Weight the RN-transformed leverage/coverage factors
    ffo_comp_rn         = rn_ffo * w.ffoDebt_Weight
    debt_ebitda_comp_rn = rn_debt_ebitda * w.debtToEBITDA_Weight
    intcov_comp_rn      = rn_intcov * w.ebitdaInterest_Weight
    leverage_comp_rn    = rn_leverage * w.totalDebtToEquity_Weight
    
    # Step 6: Combine all 6 RN-transformed weighted factors into financial_risk
    financial_risk_rn = ffo_comp_rn + debt_ebitda_comp_rn + intcov_comp_rn + leverage_comp_rn
    
    # For comparison: original (non-RN) financial risk
    ffo_comp         = ffo_to_debt_pct * w.ffoDebt_Weight
    debt_ebitda_comp = debt_to_ebitda_x * w.debtToEBITDA_Weight
    intcov_comp      = ebitda_interest_coverage_x * w.ebitdaInterest_Weight
    leverage_comp    = total_debt_to_equity_pct * w.totalDebtToEquity_Weight
    financial_risk_original = ffo_comp + debt_ebitda_comp + intcov_comp + leverage_comp

    if verbose:
        print(f"\n========== MoodysID: {moodys_id} | CPG: {cpg} ==========")
        print(f"Business Risk: {business_risk:.4f}")
        print(f"Profitability (original): {profitability_original:.4f} | RN: {profitability_rn:.4f}")
        print(f"  ROC: {return_on_capital_pct:.2f} → RN: {rn_roc:.2f}")
        print(f"  EBITDA Margin: {ebitda_margin_pct:.2f} → RN: {rn_ebitda_margin:.2f}")
        print(f"Financial Risk (original): {financial_risk_original:.4f} | RN: {financial_risk_rn:.4f}")
        print(f"  FFO: {ffo_to_debt_pct:.2f} → RN: {rn_ffo:.2f}")
        print(f"  Debt/EBITDA: {debt_to_ebitda_x:.2f} → RN: {rn_debt_ebitda:.2f}")
        print(f"  Int Cov: {ebitda_interest_coverage_x:.2f} → RN: {rn_intcov:.2f}")
        print(f"  Leverage: {total_debt_to_equity_pct:.2f} → RN: {rn_leverage:.2f}")

    # --- Dynamic weight (using RN-transformed financial_risk) ---
    std_business, std_financial = 0.6, 0.4
    factor1, factor2, factor3 = 0.08, 0.12, 0.06
    
    if business_risk > financial_risk_rn and financial_risk_rn < 6:
        b_weight = std_business + factor1*std_financial*(business_risk - financial_risk_rn)
    elif business_risk > financial_risk_rn and financial_risk_rn >= 6:
        b_weight = std_business
    elif business_risk < financial_risk_rn and financial_risk_rn <= 5.5:
        b_weight = std_business
    elif business_risk < financial_risk_rn and 5.5 < financial_risk_rn < 7:
        b_weight = std_business - (std_financial + factor2*std_financial*(business_risk - financial_risk_rn))
    elif business_risk < financial_risk_rn and financial_risk_rn >= 7:
        b_weight = std_business - (std_financial + factor3*std_financial*(business_risk - financial_risk_rn))
    else:
        b_weight = std_business
    b_weight = max(b_weight, 0.35)

    # --- Scores ---
    score_constrained   = std_business*business_risk + std_financial*financial_risk_rn
    score_unconstrained = b_weight*business_risk + (1 - b_weight)*financial_risk_rn

    SP_Corporate                = score_constrained
    SP_Corporate_Calibrated     = calibrate_exp_quadratic(SP_Corporate, calib_a, calib_b, calib_c)
    SP_Unconstrained_Calibrated = calibrate_exp_quadratic(score_unconstrained, calib_a, calib_b, calib_c)

    if verbose:
        print(f"Business Weight: {b_weight:.4f}")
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
        "Profitability_Original": profitability_original,
        "Profitability": profitability_rn,
        "Comp_Pos": comp_pos,
        "BusinessRiskAssessment": business_risk,
        "FinancialRiskAssessment_Original": financial_risk_original,
        "FinancialRiskAssessment": financial_risk_rn,
        
        # Individual RN-transformed factors (for audit trail)
        "RN_ROC": rn_roc,
        "RN_EBITDA_Margin": rn_ebitda_margin,
        "RN_FFO": rn_ffo,
        "RN_DebtEBITDA": rn_debt_ebitda,
        "RN_IntCov": rn_intcov,
        "RN_Leverage": rn_leverage,
        "ROC_Bin": roc_bin,
        "EBITDA_Margin_Bin": ebitda_margin_bin,
        "FFO_Bin": ffo_bin,
        "DebtEBITDA_Bin": debt_ebitda_bin,
        "IntCov_Bin": intcov_bin,
        "Leverage_Bin": leverage_bin,
        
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
    }

# -----------------------------
# Run the model
# -----------------------------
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
        "Profitability_Original", "Profitability", "Comp_Pos", "BusinessRiskAssessment",
        "FinancialRiskAssessment_Original", "FinancialRiskAssessment",
        "RN_ROC", "RN_EBITDA_Margin", "RN_FFO", "RN_DebtEBITDA", "RN_IntCov", "RN_Leverage",
        "ROC_Bin", "EBITDA_Margin_Bin", "FFO_Bin", "DebtEBITDA_Bin", "IntCov_Bin", "Leverage_Bin",
        "Business_Weight", "SP_Corporate", "SP_Score_Constrained", "SP_Score_Unconstrained",
        "SP_Corporate_Calibrated", "SP_Unconstrained_Calibrated",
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
        "W_CICRA", "W_CPA", "W_CA", "W_Scale", "W_OE",
        "W_TE", "W_Rev", "W_ROC", "W_EBITDA",
        "W_FFO", "W_DebtEBITDA", "W_IntCov", "W_DebtEquity",
        "Static_W_Business", "Static_W_Financial",
        "Dyn_Factor1", "Dyn_Factor2", "Dyn_Factor3",
        "Calib_A", "Calib_B", "Calib_C", "Preliminary",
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