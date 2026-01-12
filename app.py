"""
Rating Model Optimization Dashboard
Anchor Point Risk / Cyte Style
Complete Workflow with Audit Trail
"""

import streamlit as st
import requests
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import os
import json
from datetime import datetime

# Configuration
API_URL = os.environ.get("API_URL", "http://127.0.0.1:8000")

# Brand Colors - Cyte/Anchor Point Risk Style
NAVY_BLUE = "#0b188f"
DARK_BLUE = "#050a30"
LIGHT_BLUE = "#1b2ede"
GREEN_BUTTON = "#28a745"
RED_BUTTON = "#dc3545"
WHITE = "#ffffff"
LIGHT_GRAY = "#f5f7fa"
MEDIUM_GRAY = "#e0e4e8"
DARK_TEXT = "#333333"
MUTED_TEXT = "#666666"

st.set_page_config(
    page_title="Anchor Point Risk - Model Optimization",
    page_icon="⚓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS matching Cyte Risk Suite style
st.markdown(f"""
    <style>
    .main {{
        background-color: {LIGHT_GRAY};
    }}
    .block-container {{
        padding-top: 1rem;
    }}
    [data-testid="stSidebar"] {{
        background: linear-gradient(180deg, {DARK_BLUE} 0%, {NAVY_BLUE} 100%);
    }}
    [data-testid="stSidebar"] * {{
        color: {WHITE} !important;
    }}
    [data-testid="stSidebar"] .stRadio label {{
        color: {WHITE} !important;
        font-size: 14px;
    }}
    [data-testid="stSidebar"] hr {{
        border-color: rgba(255,255,255,0.2);
    }}
    h1 {{
        background-color: {NAVY_BLUE};
        color: {WHITE} !important;
        padding: 15px 20px;
        border-radius: 8px;
        margin-bottom: 20px;
        font-size: 24px !important;
    }}
    h2 {{
        color: {NAVY_BLUE} !important;
        font-size: 18px !important;
        font-weight: 600;
        border-bottom: 2px solid {NAVY_BLUE};
        padding-bottom: 8px;
        margin-top: 20px;
    }}
    h3 {{
        color: {NAVY_BLUE} !important;
        font-size: 16px !important;
        font-weight: 600;
    }}
    p, span, label {{
        color: {DARK_TEXT} !important;
    }}
    .stMarkdown p {{
        color: {DARK_TEXT} !important;
    }}
    [data-testid="stMetric"] {{
        background-color: {WHITE};
        padding: 20px;
        border-radius: 8px;
        border: 1px solid {MEDIUM_GRAY};
        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
    }}
    [data-testid="stMetric"] label {{
        color: {MUTED_TEXT} !important;
        font-size: 12px;
        text-transform: uppercase;
    }}
    [data-testid="stMetric"] [data-testid="stMetricValue"] {{
        color: {NAVY_BLUE} !important;
        font-weight: 600;
    }}
    .stButton > button {{
        background-color: {GREEN_BUTTON};
        color: {WHITE};
        border: none;
        border-radius: 4px;
        padding: 10px 24px;
        font-weight: 600;
    }}
    .stButton > button:hover {{
        background-color: #218838;
    }}
    .stDataFrame {{
        background-color: {WHITE};
        border-radius: 8px;
        border: 1px solid {MEDIUM_GRAY};
    }}
    [data-testid="stFileUploader"] {{
        background-color: {WHITE};
        border: 2px dashed {MEDIUM_GRAY};
        border-radius: 8px;
        padding: 20px;
    }}
    [data-testid="stForm"] {{
        background-color: {WHITE};
        padding: 20px;
        border-radius: 8px;
        border: 1px solid {MEDIUM_GRAY};
    }}
    .step-complete {{
        color: {GREEN_BUTTON} !important;
    }}
    .step-pending {{
        color: {MUTED_TEXT} !important;
    }}
    .step-current {{
        color: {NAVY_BLUE} !important;
        font-weight: bold;
    }}
    </style>
""", unsafe_allow_html=True)

# Initialize workflow manager
try:
    from workflow_manager import WorkflowManager
    wm = WorkflowManager()
    workflow_available = True
except ImportError:
    workflow_available = False
    wm = None

# Sidebar Logo
st.sidebar.markdown("""
    <div style="text-align: center; padding: 20px 10px; margin-bottom: 10px;">
        <div style="font-size: 22px; font-weight: bold;">⚓ Anchor Point Risk</div>
        <div style="font-size: 11px; color: rgba(255,255,255,0.7); margin-top: 5px;">Model Optimization System</div>
    </div>
""", unsafe_allow_html=True)

st.sidebar.markdown("---")

# Workflow Navigation
page = st.sidebar.radio(
    "Workflow Steps",
    [
        "1. Upload Data",
        "2. Run Baseline Model",
        "3. Baseline Analysis",
        "4. Run Optimization",
        "5. Compare Scenarios",
        "6. Export & Generate",
        "---",
        "Run History"
    ]
)

# Show current run info in sidebar
st.sidebar.markdown("---")
if 'current_run_id' in st.session_state:
    st.sidebar.markdown(f"**Current Run:**")
    st.sidebar.markdown(f"`{st.session_state['current_run_id']}`")
    if st.sidebar.button("Clear Run"):
        del st.session_state['current_run_id']
        st.rerun()
else:
    st.sidebar.markdown("*No active run*")

st.sidebar.markdown("---")
st.sidebar.markdown(f"**API:** `{API_URL}`")
st.sidebar.markdown("**v2.1.0**")
st.sidebar.markdown("[anchorpointrisk.com](https://anchorpointrisk.com)")

# Helper functions
def api_get(endpoint):
    try:
        response = requests.get(f"{API_URL}{endpoint}", timeout=10)
        return response.json() if response.status_code == 200 else None
    except:
        return None

def create_csv_download(df, filename, key_suffix=""):
    """Create a CSV download button for a dataframe"""
    csv = df.to_csv(index=False)
    st.download_button(
        label=f"📥 Download {filename}",
        data=csv,
        file_name=filename,
        mime="text/csv",
        key=f"download_{filename}_{key_suffix}"
    )

def api_post(endpoint, data=None, files=None):
    try:
        if files:
            response = requests.post(f"{API_URL}{endpoint}", files=files, timeout=300)
        else:
            response = requests.post(f"{API_URL}{endpoint}", json=data, timeout=300)
        return response.json() if response.status_code == 200 else {"error": response.text}
    except Exception as e:
        return {"error": str(e)}

def create_chart(fig):
    fig.update_layout(
        paper_bgcolor=WHITE,
        plot_bgcolor=WHITE,
        font_color=DARK_TEXT,
        title_font_color=NAVY_BLUE,
        title_font_size=16,
        legend_font_color=DARK_TEXT,
        xaxis=dict(gridcolor=MEDIUM_GRAY, linecolor=MEDIUM_GRAY),
        yaxis=dict(gridcolor=MEDIUM_GRAY, linecolor=MEDIUM_GRAY)
    )
    return fig

def get_step_status(run, step_num):
    """Get status indicator for a step"""
    if run is None:
        return "⚪" if step_num > 1 else "🔵"
    if step_num in run.steps_completed:
        return "✅"
    elif step_num == run.current_step + 1:
        return "🔵"
    else:
        return "⚪"


# ============================================================================
# STEP 1: UPLOAD DATA
# ============================================================================
if page == "1. Upload Data":
    st.title("Step 1: Upload Data")

    st.markdown("""
    Upload your rating data file (CSV or Excel). This file should contain:
    - **Client Rating**: Moody's rating for each entity
    - **Financial ratios**: FFO/Debt, Debt/EBITDA, etc.
    - **Qualitative scores**: Competitive Advantage, Operating Efficiency, etc.

    All uploaded data will be persisted for audit purposes.
    """)

    col1, col2 = st.columns([2, 1])

    with col1:
        uploaded_file = st.file_uploader(
            "Choose a file",
            type=['csv', 'xlsx'],
            help="Upload CSV or Excel file with rating data"
        )

        if uploaded_file:
            # Preview
            st.subheader("Data Preview")
            try:
                # Check file extension (case-insensitive)
                file_name = uploaded_file.name.lower()
                if file_name.endswith('.csv'):
                    df_preview = pd.read_csv(uploaded_file, nrows=10)
                elif file_name.endswith('.xlsx'):
                    df_preview = pd.read_excel(uploaded_file, nrows=10, engine='openpyxl')
                elif file_name.endswith('.xls'):
                    st.error("Old .xls format not supported. Please save as .xlsx or .csv")
                    st.stop()
                else:
                    st.error(f"Unsupported file type: {uploaded_file.name}")
                    st.stop()
            except Exception as e:
                st.error(f"Error reading file: {e}")
                st.info(f"File name: {uploaded_file.name}")
                st.stop()

            st.dataframe(df_preview, use_container_width=True)
            st.markdown(f"**Columns:** {len(df_preview.columns)} | **Preview rows:** {len(df_preview)}")

            uploaded_file.seek(0)

            if st.button("Start New Workflow Run", type="primary"):
                with st.spinner("Uploading and validating data..."):
                    # Save temp file
                    temp_path = os.path.join("output", f"temp_upload_{uploaded_file.name}")
                    os.makedirs("output", exist_ok=True)
                    with open(temp_path, 'wb') as f:
                        f.write(uploaded_file.read())

                    # Run step 1
                    if workflow_available:
                        result = wm.step1_upload_data(temp_path)
                        if result['success']:
                            st.session_state['current_run_id'] = result['run_id']
                            st.success(f"✅ Data uploaded successfully!")
                            st.info(f"**Run ID:** `{result['run_id']}`")
                            st.info(f"**Rows:** {result['row_count']} | **File Hash:** `{result['file_hash'][:16]}...`")
                            st.markdown("→ Proceed to **Step 2: Run Baseline Model**")
                        else:
                            st.error(f"Upload failed: {result.get('error')}")

                    # Cleanup temp
                    if os.path.exists(temp_path):
                        os.remove(temp_path)

    with col2:
        st.subheader("Required Columns")
        st.markdown("""
        **Minimum required:**
        - `Client Rating`

        **Recommended:**
        - `MoodysID`
        - `Moodys_Legal_Name`
        - `CICRA`
        - `FFO to Debt (%)`
        - `Debt to EBITDA (x)`
        - `Competitive Advantage`
        - `Operating Efficiency`
        """)

        st.subheader("Recent Runs")
        if workflow_available:
            runs = wm.list_runs()[:5]
            if runs:
                for run in runs:
                    st.markdown(f"• `{run['run_id']}` - {run['input_row_count']} rows")
            else:
                st.markdown("*No previous runs*")


# ============================================================================
# STEP 2: RUN BASELINE MODEL
# ============================================================================
elif page == "2. Run Baseline Model":
    st.title("Step 2: Run Baseline Model")

    if 'current_run_id' not in st.session_state:
        st.warning("⚠️ No active run. Please complete Step 1 first.")
        st.stop()

    run_id = st.session_state['current_run_id']
    run = wm.get_run(run_id) if workflow_available else None

    if run:
        st.markdown(f"**Run ID:** `{run_id}`")
        st.markdown(f"**Input Data:** {run.input_row_count} rows")

        col1, col2 = st.columns([2, 1])

        with col1:
            st.markdown("""
            This step will:
            1. Load the uploaded data
            2. Execute `sp_corporate_score.py` on each row
            3. Apply rating mappings (Moody's → S&P → Ordinal)
            4. Calculate baseline performance metrics
            5. Save all results for analysis
            """)

            if 2 in (run.steps_completed or []):
                st.success("✅ Baseline model already run for this workflow")
                st.markdown(f"**Results saved at:** `{run.baseline_results_path}`")

                if run.baseline_metrics:
                    st.subheader("Baseline Metrics")
                    metrics = run.baseline_metrics
                    if 'constrained' in metrics:
                        col_a, col_b = st.columns(2)
                        with col_a:
                            st.metric("Constrained Correlation",
                                     f"{metrics['constrained'].get('spearman_correlation', 0):.4f}")
                            st.metric("Constrained MAE",
                                     f"{metrics['constrained'].get('mae', 0):.4f}")
                        with col_b:
                            st.metric("Unconstrained Correlation",
                                     f"{metrics['unconstrained'].get('spearman_correlation', 0):.4f}")
                            st.metric("Unconstrained MAE",
                                     f"{metrics['unconstrained'].get('mae', 0):.4f}")
                    else:
                        st.metric("Correlation", f"{metrics.get('spearman_correlation', 0):.4f}")
                        st.metric("MAE", f"{metrics.get('mae', 0):.4f}")

                st.markdown("→ Proceed to **Step 3: Baseline Analysis**")

            else:
                if st.button("Run Baseline Scoring", type="primary"):
                    with st.spinner("Running scoring model on all rows... This may take a few minutes."):
                        result = wm.step2_run_baseline(run_id)
                        if result['success']:
                            st.success(f"✅ Baseline scoring complete!")
                            st.info(f"Processed: {result['total_processed']} rows | Errors: {result['errors']}")
                            st.rerun()
                        else:
                            st.error(f"Failed: {result.get('error')}")

        with col2:
            st.subheader("Scoring Function")
            st.markdown("""
            The scoring uses `sp_corporate_score.py` which calculates:
            - Business Risk Assessment
            - Financial Risk Assessment
            - Weighted Corporate Score
            - Constrained/Unconstrained ratings
            """)


# ============================================================================
# STEP 3: BASELINE ANALYSIS
# ============================================================================
elif page == "3. Baseline Analysis":
    st.title("Step 3: Baseline Analysis")

    if 'current_run_id' not in st.session_state:
        st.warning("⚠️ No active run. Please complete Steps 1-2 first.")
        st.stop()

    run_id = st.session_state['current_run_id']
    run = wm.get_run(run_id) if workflow_available else None

    if run and 2 not in (run.steps_completed or []):
        st.warning("⚠️ Baseline model not run. Please complete Step 2 first.")
        st.stop()

    # Bias Adjustment Controls
    st.markdown("### Bias Adjustment (Parallel Shift)")
    st.markdown("""
    Apply a parallel shift to predicted scores to evaluate model fit before calibration.
    A negative value shifts predictions towards better ratings (lower ordinal), positive shifts towards worse ratings.
    """)

    col1, col2, col3 = st.columns([2, 2, 1])
    with col1:
        bias_constrained = st.slider(
            "Constrained Model Bias (notches)",
            min_value=-3.0, max_value=3.0, value=0.0, step=0.5,
            help="Shift constrained model predictions. -1 = shift 1 notch towards better ratings"
        )
    with col2:
        bias_unconstrained = st.slider(
            "Unconstrained Model Bias (notches)",
            min_value=-3.0, max_value=3.0, value=0.0, step=0.5,
            help="Shift unconstrained model predictions. -1 = shift 1 notch towards better ratings"
        )
    with col3:
        st.markdown("<br>", unsafe_allow_html=True)
        apply_bias = st.button("Apply & Refresh", type="primary")

    # Show current bias if applied
    if bias_constrained != 0.0 or bias_unconstrained != 0.0:
        st.info(f"**Bias Applied:** Constrained = {bias_constrained:+.1f} notches, Unconstrained = {bias_unconstrained:+.1f} notches")

    st.markdown("---")

    # Load analysis with bias parameters
    # Reload if bias changed or button clicked
    current_bias_key = f"{bias_constrained}_{bias_unconstrained}"
    previous_bias_key = st.session_state.get('analysis_bias_key', None)

    if ('baseline_analysis' not in st.session_state or
        apply_bias or
        current_bias_key != previous_bias_key):
        with st.spinner("Loading analysis with bias adjustment..."):
            result = wm.step3_get_analysis(
                run_id,
                bias_constrained=bias_constrained,
                bias_unconstrained=bias_unconstrained
            )
            if result['success']:
                st.session_state['baseline_analysis'] = result['analysis']
                st.session_state['analysis_bias_key'] = current_bias_key
            else:
                st.error(result.get('error'))
                st.stop()

    analysis = st.session_state.get('baseline_analysis', {})

    if analysis:
        # Import constants
        try:
            from model_analysis import RATING_CATEGORIES
        except:
            RATING_CATEGORIES = ['AAA', 'AA+', 'AA', 'AA-', 'A+', 'A', 'A-', 'BBB+', 'BBB', 'BBB-',
                                'BB+', 'BB', 'BB-', 'B+', 'B', 'B-', 'CCC+', 'CCC', '<CCC']

        # Full baseline results download
        st.markdown("### Download Full Baseline Results")
        st.markdown("Export complete baseline results data for reconciliation with Excel workbook.")

        if run and run.baseline_results_path and os.path.exists(run.baseline_results_path):
            baseline_df = pd.read_csv(run.baseline_results_path)

            # Display column info
            with st.expander("View available columns"):
                col_info = pd.DataFrame({
                    'Column_Index': range(len(baseline_df.columns)),
                    'Column_Name': baseline_df.columns.tolist(),
                    'Data_Type': [str(baseline_df[col].dtype) for col in baseline_df.columns],
                    'Non_Null_Count': [baseline_df[col].notna().sum() for col in baseline_df.columns]
                })
                st.dataframe(col_info, use_container_width=True, hide_index=True)

            col1, col2, col3 = st.columns(3)
            with col1:
                create_csv_download(baseline_df, "baseline_results_full.csv", "baseline_full")
            with col2:
                # Key fields for reconciliation
                key_cols = ['MoodysID', 'Moodys_Legal_Name', 'Client Rating', 'Moodys_SP_Equivalent', 'Moodys_Ordinal',
                           'SP_Corporate', 'SP_Score_Constrained', 'SP_Score_Unconstrained',
                           'SP_Rating_Constrained_Raw', 'SP_Rating_Unconstrained_Raw',
                           'BusinessRiskAssessment', 'FinancialRiskAssessment']
                available_key_cols = [c for c in key_cols if c in baseline_df.columns]
                if available_key_cols:
                    key_df = baseline_df[available_key_cols]
                    create_csv_download(key_df, "baseline_key_fields.csv", "baseline_key")
            with col3:
                # Weight fields
                weight_cols = [c for c in baseline_df.columns if c.startswith('W_') or 'Weight' in c]
                if weight_cols:
                    id_cols = ['MoodysID', 'Client Rating']
                    avail_id = [c for c in id_cols if c in baseline_df.columns]
                    weight_df = baseline_df[avail_id + weight_cols]
                    create_csv_download(weight_df, "baseline_weights.csv", "baseline_weights")

        st.markdown("---")

        tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
            "📊 Correlation Metrics",
            "📈 Notching Distribution",
            "📈 Cumulative Notching Accuracy",
            "📉 Rating Distribution",
            "🔬 Univariate Analysis",
            "🎯 Confusion Matrix"
        ])

        with tab1:
            st.subheader("Model Correlation Metrics")
            st.markdown("Performance comparison: Constrained vs Unconstrained models against Moody's ratings")

            col1, col2 = st.columns(2)

            metrics_c = analysis.get('correlation_metrics', {}).get('constrained', {})
            metrics_u = analysis.get('correlation_metrics', {}).get('unconstrained', {})

            with col1:
                st.markdown("**Constrained Model**")
                if metrics_c:
                    st.metric("Pearson Correlation", f"{metrics_c.get('pearson_correlation', 0):.4f}")
                    st.metric("Spearman Correlation", f"{metrics_c.get('spearman_correlation', 0):.4f}")
                    st.metric("R-Squared", f"{metrics_c.get('r_squared', 0):.4f}")
                    st.metric("MAE", f"{metrics_c.get('mae', 0):.4f}")

            with col2:
                st.markdown("**Unconstrained Model**")
                if metrics_u:
                    st.metric("Pearson Correlation", f"{metrics_u.get('pearson_correlation', 0):.4f}")
                    st.metric("Spearman Correlation", f"{metrics_u.get('spearman_correlation', 0):.4f}")
                    st.metric("R-Squared", f"{metrics_u.get('r_squared', 0):.4f}")
                    st.metric("MAE", f"{metrics_u.get('mae', 0):.4f}")

            # Comparison chart
            if metrics_c and metrics_u:
                st.markdown("---")
                fig = go.Figure()
                fig.add_trace(go.Bar(
                    name='Constrained',
                    x=['Pearson', 'Spearman', 'R²'],
                    y=[metrics_c.get('pearson_correlation', 0),
                       metrics_c.get('spearman_correlation', 0),
                       metrics_c.get('r_squared', 0)],
                    marker_color=NAVY_BLUE
                ))
                fig.add_trace(go.Bar(
                    name='Unconstrained',
                    x=['Pearson', 'Spearman', 'R²'],
                    y=[metrics_u.get('pearson_correlation', 0),
                       metrics_u.get('spearman_correlation', 0),
                       metrics_u.get('r_squared', 0)],
                    marker_color=LIGHT_BLUE
                ))
                fig.update_layout(barmode='group', title='Correlation Comparison')
                st.plotly_chart(create_chart(fig), use_container_width=True)

                # CSV Download for Correlation Metrics
                st.markdown("---")
                correlation_df = pd.DataFrame({
                    'Metric': ['Pearson_Correlation', 'Spearman_Correlation', 'R_Squared', 'MAE', 'RMSE',
                               'Mean_Slope', 'Mean_Intercept', 'Median_Slope', 'Median_Intercept', 'Median_R_Squared'],
                    'Constrained_Model': [
                        metrics_c.get('pearson_correlation', ''),
                        metrics_c.get('spearman_correlation', ''),
                        metrics_c.get('r_squared', ''),
                        metrics_c.get('mae', ''),
                        metrics_c.get('rmse', ''),
                        metrics_c.get('mean_slope', ''),
                        metrics_c.get('mean_intercept', ''),
                        metrics_c.get('median_slope', ''),
                        metrics_c.get('median_intercept', ''),
                        metrics_c.get('median_r_squared', '')
                    ],
                    'Unconstrained_Model': [
                        metrics_u.get('pearson_correlation', ''),
                        metrics_u.get('spearman_correlation', ''),
                        metrics_u.get('r_squared', ''),
                        metrics_u.get('mae', ''),
                        metrics_u.get('rmse', ''),
                        metrics_u.get('mean_slope', ''),
                        metrics_u.get('mean_intercept', ''),
                        metrics_u.get('median_slope', ''),
                        metrics_u.get('median_intercept', ''),
                        metrics_u.get('median_r_squared', '')
                    ]
                })
                create_csv_download(correlation_df, "correlation_metrics.csv", "corr")

        with tab2:
            st.subheader("Notching Distribution")
            st.markdown("Distribution of rating differences (Predicted - Moody's) in notches")

            col1, col2 = st.columns(2)

            notch_c = analysis.get('notching_distribution', {}).get('constrained', {})
            notch_u = analysis.get('notching_distribution', {}).get('unconstrained', {})

            with col1:
                st.markdown("**Constrained Model**")
                if notch_c:
                    st.metric("Mean Notch Diff", f"{notch_c.get('mean_notch', 0):.2f}")
                    st.metric("Std Deviation", f"{notch_c.get('std_notch', 0):.2f}")

                    notch_counts = notch_c.get('notch_counts', {})
                    if notch_counts:
                        df_notch = pd.DataFrame([
                            {'Notch': int(k), 'Count': v}
                            for k, v in sorted(notch_counts.items(), key=lambda x: int(x[0]))
                        ])
                        fig = px.bar(df_notch, x='Notch', y='Count', title='Constrained Notching',
                                    color_discrete_sequence=[NAVY_BLUE])
                        st.plotly_chart(create_chart(fig), use_container_width=True)

            with col2:
                st.markdown("**Unconstrained Model**")
                if notch_u:
                    st.metric("Mean Notch Diff", f"{notch_u.get('mean_notch', 0):.2f}")
                    st.metric("Std Deviation", f"{notch_u.get('std_notch', 0):.2f}")

                    notch_counts = notch_u.get('notch_counts', {})
                    if notch_counts:
                        df_notch = pd.DataFrame([
                            {'Notch': int(k), 'Count': v}
                            for k, v in sorted(notch_counts.items(), key=lambda x: int(x[0]))
                        ])
                        fig = px.bar(df_notch, x='Notch', y='Count', title='Unconstrained Notching',
                                    color_discrete_sequence=[LIGHT_BLUE])
                        st.plotly_chart(create_chart(fig), use_container_width=True)

            # CSV Download for Notching Distribution
            st.markdown("---")
            if notch_c or notch_u:
                # Combine notch counts from both models
                all_notches = set()
                if notch_c and notch_c.get('notch_counts'):
                    all_notches.update([int(k) for k in notch_c['notch_counts'].keys()])
                if notch_u and notch_u.get('notch_counts'):
                    all_notches.update([int(k) for k in notch_u['notch_counts'].keys()])

                notching_df = pd.DataFrame({
                    'Notch_Difference': sorted(all_notches),
                    'Constrained_Count': [notch_c.get('notch_counts', {}).get(str(n), 0) for n in sorted(all_notches)] if notch_c else [],
                    'Unconstrained_Count': [notch_u.get('notch_counts', {}).get(str(n), 0) for n in sorted(all_notches)] if notch_u else []
                })

                # Add summary stats
                summary_df = pd.DataFrame({
                    'Statistic': ['Mean_Notch_Difference', 'Std_Deviation', 'Within_1_Notch_Pct', 'Within_2_Notch_Pct'],
                    'Constrained_Model': [
                        notch_c.get('mean_notch', ''),
                        notch_c.get('std_notch', ''),
                        notch_c.get('within_1_notch_pct', ''),
                        notch_c.get('within_2_notch_pct', '')
                    ] if notch_c else ['', '', '', ''],
                    'Unconstrained_Model': [
                        notch_u.get('mean_notch', ''),
                        notch_u.get('std_notch', ''),
                        notch_u.get('within_1_notch_pct', ''),
                        notch_u.get('within_2_notch_pct', '')
                    ] if notch_u else ['', '', '', '']
                })

                col1, col2 = st.columns(2)
                with col1:
                    create_csv_download(notching_df, "notching_distribution.csv", "notch_dist")
                with col2:
                    create_csv_download(summary_df, "notching_summary.csv", "notch_sum")

        with tab3:
            st.subheader("Cumulative Notching Accuracy")
            st.markdown("Shows cumulative percentage of ratings within various notch difference ranges")

            cum_notch_c = analysis.get('cumulative_notching_accuracy', {}).get('constrained', {})
            cum_notch_u = analysis.get('cumulative_notching_accuracy', {}).get('unconstrained', {})

            if cum_notch_c and 'cumulative_accuracy' in cum_notch_c:
                # Create dataframes for both models
                cum_df_c = pd.DataFrame(cum_notch_c['cumulative_accuracy'])
                cum_df_u = pd.DataFrame(cum_notch_u['cumulative_accuracy']) if cum_notch_u and 'cumulative_accuracy' in cum_notch_u else None

                # Display table with both models
                if cum_df_u is not None:
                    display_df = pd.DataFrame({
                        'Notching': cum_df_c['notching'],
                        'Con': cum_df_c['con'],
                        'Not_Con': cum_df_c['not_con'],
                        'Cal': cum_df_c['cal'],
                        'Con_Pct': cum_df_c['con_pct'].apply(lambda x: f"{x:.2f}%"),
                        'Not_Con_Pct': cum_df_c['not_con_pct'].apply(lambda x: f"{x:.2f}%"),
                        'Cal_Pct': cum_df_c['cal_pct'].apply(lambda x: f"{x:.2f}%")
                    })
                    st.markdown("**Constrained Model**")
                    st.dataframe(display_df, use_container_width=True, hide_index=True)

                    display_df_u = pd.DataFrame({
                        'Notching': cum_df_u['notching'],
                        'Con': cum_df_u['con'],
                        'Not_Con': cum_df_u['not_con'],
                        'Cal': cum_df_u['cal'],
                        'Con_Pct': cum_df_u['con_pct'].apply(lambda x: f"{x:.2f}%"),
                        'Not_Con_Pct': cum_df_u['not_con_pct'].apply(lambda x: f"{x:.2f}%"),
                        'Cal_Pct': cum_df_u['cal_pct'].apply(lambda x: f"{x:.2f}%")
                    })
                    st.markdown("**Unconstrained Model**")
                    st.dataframe(display_df_u, use_container_width=True, hide_index=True)

                    # Create cumulative accuracy chart
                    st.markdown("---")
                    fig = go.Figure()
                    fig.add_trace(go.Scatter(
                        x=cum_df_c['notching'],
                        y=cum_df_c['con_pct'],
                        mode='lines+markers',
                        name='Constrained',
                        line=dict(color=NAVY_BLUE, width=3),
                        marker=dict(size=8)
                    ))
                    fig.add_trace(go.Scatter(
                        x=cum_df_u['notching'],
                        y=cum_df_u['con_pct'],
                        mode='lines+markers',
                        name='Unconstrained',
                        line=dict(color=LIGHT_BLUE, width=3),
                        marker=dict(size=8)
                    ))
                    fig.update_layout(
                        title='Cumulative Notching Accuracy',
                        xaxis_title='Notch Difference Threshold (±)',
                        yaxis_title='Cumulative Percentage (%)',
                        yaxis=dict(range=[0, 105]),
                        hovermode='x unified'
                    )
                    st.plotly_chart(create_chart(fig), use_container_width=True)

                    # CSV Download for Cumulative Notching Accuracy
                    st.markdown("---")
                    # Combine both models into one CSV
                    combined_cum_df = pd.DataFrame({
                        'Notching': cum_df_c['notching'],
                        'Constrained_Con': cum_df_c['con'],
                        'Constrained_Not_Con': cum_df_c['not_con'],
                        'Constrained_Cal': cum_df_c['cal'],
                        'Constrained_Con_Pct': cum_df_c['con_pct'],
                        'Constrained_Not_Con_Pct': cum_df_c['not_con_pct'],
                        'Constrained_Cal_Pct': cum_df_c['cal_pct'],
                        'Unconstrained_Con': cum_df_u['con'],
                        'Unconstrained_Not_Con': cum_df_u['not_con'],
                        'Unconstrained_Cal': cum_df_u['cal'],
                        'Unconstrained_Con_Pct': cum_df_u['con_pct'],
                        'Unconstrained_Not_Con_Pct': cum_df_u['not_con_pct'],
                        'Unconstrained_Cal_Pct': cum_df_u['cal_pct']
                    })
                    create_csv_download(combined_cum_df, "cumulative_notching_accuracy.csv", "cum_notch_acc")

        with tab4:
            st.subheader("Rating Distribution Comparison")

            dist_c = analysis.get('rating_distribution', {}).get('constrained', {})
            dist_u = analysis.get('rating_distribution', {}).get('unconstrained', {})

            if dist_c and 'actual' in dist_c:
                # Create comparison table
                dist_df = pd.DataFrame({
                    'Rating': RATING_CATEGORIES,
                    "Moody's": [dist_c['actual'].get(r, 0) for r in RATING_CATEGORIES],
                    'Constrained': [dist_c['predicted'].get(r, 0) for r in RATING_CATEGORIES],
                    'Unconstrained': [dist_u.get('predicted', {}).get(r, 0) for r in RATING_CATEGORIES]
                })
                st.dataframe(dist_df, use_container_width=True, hide_index=True)

                # Chart
                fig = go.Figure()
                fig.add_trace(go.Bar(name="Moody's", x=RATING_CATEGORIES,
                                    y=[dist_c['actual'].get(r, 0) for r in RATING_CATEGORIES],
                                    marker_color='#6c757d'))
                fig.add_trace(go.Bar(name='Constrained', x=RATING_CATEGORIES,
                                    y=[dist_c['predicted'].get(r, 0) for r in RATING_CATEGORIES],
                                    marker_color=NAVY_BLUE))
                fig.add_trace(go.Bar(name='Unconstrained', x=RATING_CATEGORIES,
                                    y=[dist_u.get('predicted', {}).get(r, 0) for r in RATING_CATEGORIES],
                                    marker_color=LIGHT_BLUE))
                fig.update_layout(barmode='group', title='Rating Distribution', xaxis_tickangle=-45)
                st.plotly_chart(create_chart(fig), use_container_width=True)

                # CSV Download for Rating Distribution
                st.markdown("---")
                # Detailed distribution with counts and percentages
                rating_dist_df = pd.DataFrame({
                    'Rating_Category': RATING_CATEGORIES,
                    'Moodys_Count': [dist_c['actual'].get(r, 0) for r in RATING_CATEGORIES],
                    'Moodys_Pct': [dist_c.get('actual_pct', {}).get(r, 0) for r in RATING_CATEGORIES],
                    'Constrained_Count': [dist_c['predicted'].get(r, 0) for r in RATING_CATEGORIES],
                    'Constrained_Pct': [dist_c.get('predicted_pct', {}).get(r, 0) for r in RATING_CATEGORIES],
                    'Unconstrained_Count': [dist_u.get('predicted', {}).get(r, 0) for r in RATING_CATEGORIES],
                    'Unconstrained_Pct': [dist_u.get('predicted_pct', {}).get(r, 0) for r in RATING_CATEGORIES]
                })
                create_csv_download(rating_dist_df, "rating_distribution.csv", "rating_dist")

        with tab5:
            st.subheader("Univariate Ratio Analysis")
            st.markdown("Mean and median financial ratios by Moody's rating category")

            ratio_analysis = analysis.get('ratio_analysis', {})
            if ratio_analysis:
                # Summary Table: Show all regression approaches across all ratios
                st.markdown("#### Summary: All Regression Approaches")

                summary_data = []
                for ratio_name, ratio_data in ratio_analysis.items():
                    row = {'Ratio': ratio_name}

                    # Raw data
                    if 'raw' in ratio_data:
                        raw = ratio_data['raw']
                        row['Raw_Mean_R²'] = f"{raw.get('mean_r_squared', 0):.1%}"
                        row['Raw_Median_R²'] = f"{raw.get('median_r_squared', 0):.1%}"
                        row['Raw_Mean_Slope'] = f"{raw.get('mean_slope', 0):.4f}"
                        row['Raw_Median_Slope'] = f"{raw.get('median_slope', 0):.4f}"

                    # Score data
                    if 'score' in ratio_data:
                        score = ratio_data['score']
                        row['Score_Mean_R²'] = f"{score.get('mean_r_squared', 0):.1%}"
                        row['Score_Median_R²'] = f"{score.get('median_r_squared', 0):.1%}"
                        row['Score_Mean_Slope'] = f"{score.get('mean_slope', 0):.4f}"
                        row['Score_Median_Slope'] = f"{score.get('median_slope', 0):.4f}"

                    # Country_RN data
                    if 'country_rn' in ratio_data:
                        country_rn = ratio_data['country_rn']
                        row['Country_RN_Mean_R²'] = f"{country_rn.get('mean_r_squared', 0):.1%}"
                        row['Country_RN_Median_R²'] = f"{country_rn.get('median_r_squared', 0):.1%}"
                        row['Country_RN_Mean_Slope'] = f"{country_rn.get('mean_slope', 0):.4f}"
                        row['Country_RN_Median_Slope'] = f"{country_rn.get('median_slope', 0):.4f}"

                    # CICRA_RN data
                    if 'cicra_rn' in ratio_data:
                        cicra_rn = ratio_data['cicra_rn']
                        row['CICRA_RN_Mean_R²'] = f"{cicra_rn.get('mean_r_squared', 0):.1%}"
                        row['CICRA_RN_Median_R²'] = f"{cicra_rn.get('median_r_squared', 0):.1%}"
                        row['CICRA_RN_Mean_Slope'] = f"{cicra_rn.get('mean_slope', 0):.4f}"
                        row['CICRA_RN_Median_Slope'] = f"{cicra_rn.get('median_slope', 0):.4f}"

                    summary_data.append(row)

                if summary_data:
                    summary_df = pd.DataFrame(summary_data)
                    st.dataframe(summary_df, use_container_width=True, hide_index=True)

                    # CSV Download for summary
                    summary_csv = summary_df.to_csv(index=False)
                    st.download_button(
                        label="Download Summary Table (CSV)",
                        data=summary_csv,
                        file_name=f"univariate_regression_summary_{st.session_state.current_run_id}.csv",
                        mime="text/csv",
                        key="download_univariate_summary"
                    )

                st.markdown("---")
                st.markdown("#### Detailed Ratio Analysis")

                # Initialize session state for persistent view mode
                if 'univariate_view_mode' not in st.session_state:
                    st.session_state.univariate_view_mode = "Raw"

                col1, col2 = st.columns([3, 1])
                with col1:
                    ratio_names = list(ratio_analysis.keys())
                    selected_ratio = st.selectbox("Select Ratio", ratio_names, key="univariate_ratio_selector")
                with col2:
                    # Check which RN mappings are available for ANY ratio (to show consistent options)
                    all_view_options = ["Raw", "Score"]
                    has_any_country_rn = any('country_rn' in ratio_analysis.get(r, {}) for r in ratio_analysis.keys())
                    has_any_cicra_rn = any('cicra_rn' in ratio_analysis.get(r, {}) for r in ratio_analysis.keys())

                    if has_any_country_rn:
                        all_view_options.append("Country_RN")
                    if has_any_cicra_rn:
                        all_view_options.append("CICRA_RN")

                    # Ensure current selection is valid, otherwise reset to Raw
                    if st.session_state.univariate_view_mode not in all_view_options:
                        st.session_state.univariate_view_mode = "Raw"

                    view_mode = st.radio("View", all_view_options,
                                        horizontal=True,
                                        key="univariate_view_mode_radio",
                                        index=all_view_options.index(st.session_state.univariate_view_mode))

                    # Update session state to persist selection
                    st.session_state.univariate_view_mode = view_mode

                # Select which data to display based on view mode
                if view_mode == 'Raw':
                    data_key = 'raw'
                elif view_mode == 'Score':
                    data_key = 'score'
                elif view_mode == 'Country_RN':
                    data_key = 'country_rn'
                elif view_mode == 'CICRA_RN':
                    data_key = 'cicra_rn'
                else:
                    data_key = 'raw'  # Fallback
                ratio_data = ratio_analysis.get(selected_ratio, {})

                # Debug: Show available data keys
                available_keys = list(ratio_data.keys())
                if data_key not in ratio_data:
                    st.warning(f"⚠️ {view_mode} data not available for {selected_ratio}. Available: {available_keys}")
                    st.info("This might indicate the RN columns are missing from the baseline results. Please re-run Step 2 (Run Baseline).")

                if data_key in ratio_data:
                    data = ratio_data[data_key]

                    col1, col2, col3, col4 = st.columns(4)
                    with col1:
                        st.metric("Mean R²", f"{data.get('mean_r_squared', 0):.2%}")
                    with col2:
                        st.metric("Mean Slope", f"{data.get('mean_slope', 0):.4f}")
                    with col3:
                        st.metric("Median R²", f"{data.get('median_r_squared', 0):.2%}")
                    with col4:
                        total_count = sum([c for c in data.get('counts', {}).values() if c is not None])
                        st.metric("Total Count", f"{total_count}")

                    # Chart with dual y-axes
                    ratings = list(data.get('mean_values', {}).keys())
                    means = [data['mean_values'].get(r) for r in ratings]
                    medians = [data['median_values'].get(r) for r in ratings]
                    counts = [data.get('counts', {}).get(r, 0) for r in ratings]

                    chart_data = [(r, m, med, c) for r, m, med, c in zip(ratings, means, medians, counts)
                                 if m is not None and med is not None]
                    if chart_data:
                        chart_df = pd.DataFrame(chart_data, columns=['Rating', 'Mean', 'Median', 'Count'])

                        # Create figure with secondary y-axis
                        from plotly.subplots import make_subplots
                        fig = make_subplots(specs=[[{"secondary_y": True}]])

                        # Add ratio traces (primary y-axis)
                        fig.add_trace(go.Scatter(x=chart_df['Rating'], y=chart_df['Mean'],
                                                mode='lines+markers', name='Mean',
                                                line=dict(color=NAVY_BLUE, width=2),
                                                marker=dict(size=8)),
                                     secondary_y=False)
                        fig.add_trace(go.Scatter(x=chart_df['Rating'], y=chart_df['Median'],
                                                mode='lines+markers', name='Median',
                                                line=dict(color=GREEN_BUTTON, width=2),
                                                marker=dict(size=8)),
                                     secondary_y=False)

                        # Add count bars (secondary y-axis)
                        fig.add_trace(go.Bar(x=chart_df['Rating'], y=chart_df['Count'],
                                            name='Count', marker_color='rgba(200, 200, 200, 0.3)',
                                            showlegend=True),
                                     secondary_y=True)

                        # Set titles and axis labels
                        if view_mode == "Score":
                            title_suffix = " (Score)"
                        elif view_mode == "Country_RN":
                            title_suffix = " (Country RN)"
                        elif view_mode == "CICRA_RN":
                            title_suffix = " (CICRA RN)"
                        else:
                            title_suffix = ""
                        fig.update_layout(
                            title=f'{selected_ratio}{title_suffix} by Rating',
                            xaxis_tickangle=-45,
                            hovermode='x unified',
                            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
                        )
                        fig.update_yaxes(title_text="Ratio Value", secondary_y=False)
                        fig.update_yaxes(title_text="Count", secondary_y=True)

                        st.plotly_chart(create_chart(fig), use_container_width=True)

                        # CSV Download for Univariate Ratio Analysis
                        st.markdown("---")
                        # Create detailed ratio data with proper field names
                        view_suffix = f"_{view_mode.replace(' ', '_')}" if view_mode != "Raw" else ""
                        ratio_df = pd.DataFrame({
                            'Moodys_Rating': ratings,
                            f'{selected_ratio}_Mean{view_suffix}': means,
                            f'{selected_ratio}_Median{view_suffix}': medians,
                            f'{selected_ratio}_Count': [data.get('counts', {}).get(r, '') for r in ratings],
                            f'{selected_ratio}_Std': [data.get('std_values', {}).get(r, '') for r in ratings]
                        })

                        # Summary statistics
                        summary_ratio_df = pd.DataFrame({
                            'Ratio_Name': [f"{selected_ratio}{view_suffix}"],
                            'View_Mode': [view_mode],
                            'Mean_R_Squared': [data.get('mean_r_squared', '')],
                            'Median_R_Squared': [data.get('median_r_squared', '')],
                            'Mean_Slope': [data.get('mean_slope', '')],
                            'Mean_Intercept': [data.get('mean_intercept', '')],
                            'Median_Slope': [data.get('median_slope', '')],
                            'Median_Intercept': [data.get('median_intercept', '')]
                        })

                        col1, col2 = st.columns(2)
                        with col1:
                            safe_name = selected_ratio.replace(' ', '_').replace('(', '').replace(')', '').replace('%', 'pct')
                            create_csv_download(ratio_df, f"ratio_{safe_name}{view_suffix}_by_rating.csv", f"ratio_{safe_name}{view_suffix}")
                        with col2:
                            create_csv_download(summary_ratio_df, f"ratio_{safe_name}{view_suffix}_summary.csv", f"ratio_sum_{safe_name}{view_suffix}")

                # Download all ratios combined
                st.markdown("---")
                st.markdown("**Download All Ratios:**")
                all_ratios_data = []
                for ratio_name, ratio_data in ratio_analysis.items():
                    if 'raw' in ratio_data:
                        raw_data = ratio_data['raw']
                        for rating in raw_data.get('mean_values', {}).keys():
                            all_ratios_data.append({
                                'Ratio_Name': ratio_name,
                                'Moodys_Rating': rating,
                                'Mean_Value': raw_data['mean_values'].get(rating, ''),
                                'Median_Value': raw_data['median_values'].get(rating, ''),
                                'Count': raw_data.get('counts', {}).get(rating, ''),
                                'Std_Dev': raw_data.get('std_values', {}).get(rating, '')
                            })
                if all_ratios_data:
                    all_ratios_df = pd.DataFrame(all_ratios_data)
                    create_csv_download(all_ratios_df, "all_ratios_by_rating.csv", "all_ratios")
            else:
                st.info("No ratio analysis data available")

        with tab6:
            st.subheader("Confusion Matrix")
            st.markdown("Predicted vs Actual rating comparison (heatmap)")

            model_type = st.radio("Model", ["Constrained", "Unconstrained"], horizontal=True)
            confusion = analysis.get('confusion_matrix', {}).get(model_type.lower(), {})

            if confusion and 'matrix' in confusion:
                matrix = confusion['matrix']
                categories = confusion['categories']

                # Build z_data with AAA at top (index 0) to <CCC at bottom
                z_data = [[matrix.get(a, {}).get(p, 0) for p in categories] for a in categories]

                # Display rating categories header
                st.markdown("**Rating Categories (AAA=Best → <CCC=Worst):**")
                st.markdown(f"`{' | '.join(categories)}`")

                # Create confusion matrix table (AAA at top)
                st.markdown("---")
                st.markdown(f"**{model_type} Model - Confusion Matrix Table**")
                st.markdown("*Rows = Moody's Actual Rating, Columns = Model Predicted Rating*")

                # Create dataframe for display with AAA at top
                confusion_table_df = pd.DataFrame(z_data, index=categories, columns=categories)
                confusion_table_df.index.name = "Moody's Actual"

                # Add row totals
                confusion_table_df['Row_Total'] = confusion_table_df.sum(axis=1)

                # Display the table
                st.dataframe(confusion_table_df, use_container_width=True)

                # Heatmap with AAA at top (reverse y-axis)
                st.markdown("---")
                fig = go.Figure(data=go.Heatmap(
                    z=z_data, x=categories, y=categories,
                    colorscale='Blues', text=z_data, texttemplate="%{text}",
                    textfont={"size": 9}, hoverongaps=False
                ))
                fig.update_layout(
                    title=f'{model_type}: Predicted vs Actual (AAA at top)',
                    xaxis_title='Predicted Rating', yaxis_title="Moody's Actual Rating",
                    xaxis_tickangle=-45, height=650,
                    yaxis=dict(autorange='reversed')  # AAA at top, <CCC at bottom
                )
                st.plotly_chart(create_chart(fig), use_container_width=True)

                # Diagonal stats
                total = sum(sum(row) for row in z_data)
                diagonal = sum(z_data[i][i] for i in range(len(categories)))
                within_1 = sum(z_data[i][j] for i in range(len(categories))
                              for j in range(len(categories)) if abs(i-j) <= 1)
                within_2 = sum(z_data[i][j] for i in range(len(categories))
                              for j in range(len(categories)) if abs(i-j) <= 2)

                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Exact Match", f"{diagonal/total*100:.1f}%" if total > 0 else "0%")
                with col2:
                    st.metric("Within 1 Notch", f"{within_1/total*100:.1f}%" if total > 0 else "0%")
                with col3:
                    st.metric("Total Observations", f"{total:,}")

                # CSV Download for Confusion Matrix
                st.markdown("---")
                # Create confusion matrix as dataframe with Actual ratings as rows, Predicted as columns
                # AAA at top (row 0), <CCC at bottom
                confusion_df = pd.DataFrame(z_data, index=categories, columns=categories)
                confusion_df.index.name = 'Moodys_Actual_Rating'
                confusion_df = confusion_df.reset_index()
                # Add header row showing predicted ratings
                header_row = pd.DataFrame([['Predicted→'] + categories], columns=confusion_df.columns)

                # Summary statistics
                confusion_summary_df = pd.DataFrame({
                    'Metric': ['Total_Observations', 'Exact_Match_Count', 'Exact_Match_Pct',
                               'Within_1_Notch_Count', 'Within_1_Notch_Pct',
                               'Within_2_Notch_Count', 'Within_2_Notch_Pct'],
                    f'{model_type}_Model': [
                        total,
                        diagonal,
                        round(diagonal/total*100, 2) if total > 0 else 0,
                        within_1,
                        round(within_1/total*100, 2) if total > 0 else 0,
                        within_2,
                        round(within_2/total*100, 2) if total > 0 else 0
                    ]
                })

                col1, col2 = st.columns(2)
                with col1:
                    create_csv_download(confusion_df, f"confusion_matrix_{model_type.lower()}.csv", f"conf_{model_type.lower()}")
                with col2:
                    create_csv_download(confusion_summary_df, f"confusion_summary_{model_type.lower()}.csv", f"conf_sum_{model_type.lower()}")

        st.markdown("---")
        st.markdown("→ Proceed to **Step 4: Run Optimization** to find better weight configurations")


# ============================================================================
# STEP 4: RUN OPTIMIZATION
# ============================================================================
elif page == "4. Run Optimization":
    st.title("Step 4: Run Optimization")

    if 'current_run_id' not in st.session_state:
        st.warning("⚠️ No active run. Please complete Steps 1-3 first.")
        st.stop()

    run_id = st.session_state['current_run_id']
    run = wm.get_run(run_id) if workflow_available else None

    if run and 2 not in (run.steps_completed or []):
        st.warning("⚠️ Baseline not run. Please complete Step 2 first.")
        st.stop()

    st.markdown(f"**Run ID:** `{run_id}`")

    col1, col2 = st.columns([1, 2])

    with col1:
        st.subheader("Optimization Settings")

        n_iterations = st.slider("Iterations", 10, 200, 50, 10,
                                help="More iterations = better results but slower")
        population_size = st.slider("Population Size", 10, 50, 20, 5,
                                   help="Number of weight configurations per generation")
        top_k = st.slider("Top Scenarios to Keep", 3, 10, 5,
                         help="Number of best scenarios to save")

        st.markdown("---")

        if run and 4 in (run.steps_completed or []):
            st.success("✅ Optimization already complete")
            st.markdown("→ Proceed to **Step 5: Compare Scenarios**")
        else:
            if st.button("Start Optimization", type="primary", use_container_width=True):
                config = {
                    'n_iterations': n_iterations,
                    'population_size': population_size,
                    'top_k': top_k
                }
                with st.spinner(f"Running optimization ({n_iterations} iterations)... This may take 1-3 minutes."):
                    result = wm.step4_run_optimization(run_id, config)
                    if result['success']:
                        st.success("✅ Optimization complete!")
                        st.session_state['scenarios'] = result['scenarios']
                        st.rerun()
                    else:
                        st.error(f"Failed: {result.get('error')}")

    with col2:
        st.subheader("Optimization Results")

        scenarios = run.scenarios if run else st.session_state.get('scenarios', [])

        if scenarios:
            for s in scenarios:
                with st.expander(f"Rank #{s['rank']}: MAE = {s['metrics'].get('mae', 0):.4f}"):
                    col_a, col_b = st.columns(2)
                    with col_a:
                        st.markdown("**Metrics:**")
                        st.json(s['metrics'])
                    with col_b:
                        st.markdown("**Weights:**")
                        st.json(s['global_weights'])
        else:
            st.info("Run optimization to see scenarios here")


# ============================================================================
# STEP 5: COMPARE SCENARIOS
# ============================================================================
elif page == "5. Compare Scenarios":
    st.title("Step 5: Compare Scenarios vs Baseline")

    if 'current_run_id' not in st.session_state:
        st.warning("⚠️ No active run. Please complete Steps 1-4 first.")
        st.stop()

    run_id = st.session_state['current_run_id']
    run = wm.get_run(run_id) if workflow_available else None

    if run and 4 not in (run.steps_completed or []):
        st.warning("⚠️ Optimization not run. Please complete Step 4 first.")
        st.stop()

    # Get comparison
    if st.button("Load Comparison") or 'scenario_comparison' in st.session_state:
        if 'scenario_comparison' not in st.session_state:
            result = wm.step5_compare_scenarios(run_id)
            if result['success']:
                st.session_state['scenario_comparison'] = result['comparison']
            else:
                st.error(result.get('error'))
                st.stop()

        comparison = st.session_state['scenario_comparison']

        # Baseline metrics
        st.subheader("Baseline Performance")
        baseline = comparison.get('baseline', {})
        col1, col2, col3 = st.columns(3)
        with col1:
            baseline_mae = baseline.get('mae', baseline.get('constrained', {}).get('mae', 'N/A'))
            st.metric("Baseline MAE", f"{baseline_mae:.4f}" if isinstance(baseline_mae, float) else baseline_mae)
        with col2:
            baseline_corr = baseline.get('spearman_correlation',
                                        baseline.get('constrained', {}).get('spearman_correlation', 'N/A'))
            st.metric("Baseline Correlation", f"{baseline_corr:.4f}" if isinstance(baseline_corr, float) else baseline_corr)
        with col3:
            st.metric("Observations", baseline.get('total_processed', 'N/A'))

        st.markdown("---")

        # Scenario comparison table
        st.subheader("Top Scenarios vs Baseline")

        scenarios = comparison.get('scenarios', [])
        if scenarios:
            comp_data = []
            for s in scenarios:
                comp_data.append({
                    'Rank': s['rank'],
                    'Scenario': s['scenario_id'][-15:],
                    'MAE': s['metrics'].get('mae', 0),
                    'Correlation': s['metrics'].get('correlation', 0),
                    'MAE Improvement': f"{s.get('improvement', {}).get('mae_reduction', 0):.1f}%",
                    'Business Wt': s['weights'].get('business_weight', 0.6)
                })

            st.dataframe(pd.DataFrame(comp_data), use_container_width=True, hide_index=True)

            # Comparison chart
            fig = go.Figure()

            # Add baseline line
            if isinstance(baseline_mae, (int, float)):
                fig.add_hline(y=baseline_mae, line_dash="dash", line_color="red",
                             annotation_text="Baseline MAE")

            # Add scenario bars
            fig.add_trace(go.Bar(
                x=[f"#{s['rank']}" for s in scenarios],
                y=[s['metrics'].get('mae', 0) for s in scenarios],
                marker_color=NAVY_BLUE,
                name='Scenario MAE'
            ))

            fig.update_layout(title='Scenario MAE Comparison', yaxis_title='MAE')
            st.plotly_chart(create_chart(fig), use_container_width=True)

        st.markdown("---")
        st.markdown("→ Proceed to **Step 6: Export & Generate** to select a scenario and generate outputs")


# ============================================================================
# STEP 6: EXPORT & GENERATE
# ============================================================================
elif page == "6. Export & Generate":
    st.title("Step 6: Export & Generate")

    if 'current_run_id' not in st.session_state:
        st.warning("⚠️ No active run. Please complete Steps 1-5 first.")
        st.stop()

    run_id = st.session_state['current_run_id']
    run = wm.get_run(run_id) if workflow_available else None

    if run and 4 not in (run.steps_completed or []):
        st.warning("⚠️ Optimization not run. Please complete Step 4 first.")
        st.stop()

    st.markdown(f"**Run ID:** `{run_id}`")

    col1, col2 = st.columns([1, 1])

    with col1:
        st.subheader("Select Scenario")

        scenarios = run.scenarios if run else []
        if scenarios:
            scenario_options = {
                f"Rank #{s['rank']}: MAE={s['metrics'].get('mae', 0):.4f}": s['scenario_id']
                for s in scenarios
            }
            selected_display = st.selectbox("Choose scenario to deploy", list(scenario_options.keys()))
            selected_id = scenario_options[selected_display]

            # Show details
            selected = next((s for s in scenarios if s['scenario_id'] == selected_id), None)
            if selected:
                st.markdown("**Selected Weights:**")
                st.json(selected['global_weights'])

        st.markdown("---")
        st.subheader("Notes")
        notes = st.text_area("Add notes for the audit report",
                            placeholder="Describe why this scenario was selected...",
                            height=100)

    with col2:
        st.subheader("Generate Outputs")

        if run and run.status == 'completed':
            st.success("✅ Workflow completed!")
            st.markdown(f"**Report:** `{run.report_path}`")
            st.markdown(f"**Code:** `{run.generated_code_path}`")

            # Download buttons
            if run.report_path and os.path.exists(run.report_path):
                with open(run.report_path, 'r') as f:
                    report_content = f.read()
                st.download_button(
                    "📄 Download Report",
                    report_content,
                    file_name=f"model_update_report_{run_id}.txt",
                    mime="text/plain"
                )

            if run.generated_code_path and os.path.exists(run.generated_code_path):
                with open(run.generated_code_path, 'r') as f:
                    code_content = f.read()
                st.download_button(
                    "🐍 Download Code",
                    code_content,
                    file_name=f"sp_corporate_score_optimized.py",
                    mime="text/plain"
                )

            # Download audit package
            st.markdown("---")
            if st.button("📦 Download Full Audit Package"):
                zip_path = os.path.join("output", f"audit_{run_id}.zip")
                result = wm.download_audit_package(run_id, zip_path)
                if result['success']:
                    with open(result['zip_path'], 'rb') as f:
                        st.download_button(
                            "💾 Save Audit ZIP",
                            f.read(),
                            file_name=f"audit_package_{run_id}.zip",
                            mime="application/zip"
                        )

        else:
            if st.button("Generate Report & Code", type="primary", use_container_width=True):
                with st.spinner("Generating outputs..."):
                    result = wm.step6_select_and_export(run_id, selected_id, notes)
                    if result['success']:
                        st.success("✅ Generation complete!")
                        st.rerun()
                    else:
                        st.error(f"Failed: {result.get('error')}")

    st.markdown("---")
    st.subheader("Audit Trail")
    st.markdown("""
    All artifacts from this workflow run are persisted:
    - **Input data** with SHA256 hash
    - **Baseline results** (full scoring output)
    - **Optimization history** (all generations)
    - **Top scenarios** with weights and metrics
    - **Selection notes** and timestamp
    - **Generated code** and report
    """)


# ============================================================================
# RUN HISTORY
# ============================================================================
elif page == "Run History":
    st.title("Workflow Run History")

    if workflow_available:
        runs = wm.list_runs()

        if runs:
            st.dataframe(
                pd.DataFrame(runs),
                use_container_width=True,
                hide_index=True
            )

            st.markdown("---")
            st.subheader("Load Previous Run")

            run_ids = [r['run_id'] for r in runs]
            selected_run = st.selectbox("Select run to load", run_ids)

            if st.button("Load Run"):
                st.session_state['current_run_id'] = selected_run
                st.success(f"Loaded run: {selected_run}")
                st.rerun()

            st.markdown("---")
            st.subheader("Download Artifacts")

            if selected_run:
                artifacts = wm.get_run_artifacts(selected_run)
                if artifacts:
                    st.markdown(f"**Artifacts for `{selected_run}`:**")
                    for name, path in artifacts.items():
                        st.markdown(f"- {name}")
        else:
            st.info("No workflow runs found. Start a new run from Step 1.")
    else:
        st.error("Workflow manager not available")
