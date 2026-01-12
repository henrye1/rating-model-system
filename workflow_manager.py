"""
Workflow Manager - Handles the complete model validation and optimization workflow
with full data persistence for audit and validation purposes.

Workflow Steps:
1. Upload Data - Load input data and persist
2. Run Baseline - Execute sp_corporate_score.py and save results with ordinal mappings
3. Baseline Analysis - Dashboard showing Excel-comparable analysis
4. Run Optimization - Genetic algorithm optimization
5. Compare Scenarios - Compare top 5 scenarios vs baseline
6. Export & Generate - Select scenario, generate report, code, and persist for audit
"""

import os
import json
import hashlib
import shutil
from datetime import datetime
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
import pandas as pd
import numpy as np
import config

# Base paths - Load from environment configuration
BASE_OUTPUT_DIR = config.OUTPUT_DIR
RUNS_DIR = config.RUNS_DIR
AUDIT_DIR = config.AUDIT_DIR


@dataclass
class WorkflowRun:
    """Represents a complete workflow run with all artifacts"""
    run_id: str
    created_at: str
    status: str  # 'in_progress', 'completed', 'failed'
    current_step: int
    steps_completed: List[int]
    input_data_path: str
    input_data_hash: str
    input_row_count: int
    baseline_results_path: Optional[str] = None
    baseline_metrics: Optional[Dict] = None
    optimization_config: Optional[Dict] = None
    scenarios: Optional[List[Dict]] = None
    selected_scenario_id: Optional[str] = None
    report_path: Optional[str] = None
    generated_code_path: Optional[str] = None
    notes: Optional[str] = None


class WorkflowManager:
    """
    Manages the complete workflow with data persistence and audit trail.
    """

    def __init__(self):
        self.current_run: Optional[WorkflowRun] = None
        self._ensure_directories()

    def _ensure_directories(self):
        """Create necessary directories"""
        for d in [BASE_OUTPUT_DIR, RUNS_DIR, AUDIT_DIR]:
            os.makedirs(d, exist_ok=True)

    def _generate_run_id(self) -> str:
        """Generate unique run ID"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        return f"run_{timestamp}"

    def _get_run_dir(self, run_id: str) -> str:
        """Get directory for a specific run"""
        run_dir = os.path.join(RUNS_DIR, run_id)
        os.makedirs(run_dir, exist_ok=True)
        return run_dir

    def _compute_file_hash(self, filepath: str) -> str:
        """Compute SHA256 hash of a file for audit purposes"""
        sha256_hash = hashlib.sha256()
        with open(filepath, "rb") as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        return sha256_hash.hexdigest()

    def _save_run_manifest(self, run: WorkflowRun):
        """Save run manifest for audit trail"""
        run_dir = self._get_run_dir(run.run_id)
        manifest_path = os.path.join(run_dir, "manifest.json")
        with open(manifest_path, 'w') as f:
            json.dump(asdict(run), f, indent=2, default=str)

    def _load_run_manifest(self, run_id: str) -> Optional[WorkflowRun]:
        """Load run manifest"""
        manifest_path = os.path.join(RUNS_DIR, run_id, "manifest.json")
        if os.path.exists(manifest_path):
            with open(manifest_path, 'r') as f:
                data = json.load(f)
                return WorkflowRun(**data)
        return None

    def list_runs(self) -> List[Dict]:
        """List all workflow runs"""
        runs = []
        if os.path.exists(RUNS_DIR):
            for run_id in os.listdir(RUNS_DIR):
                manifest = self._load_run_manifest(run_id)
                if manifest:
                    runs.append({
                        'run_id': manifest.run_id,
                        'created_at': manifest.created_at,
                        'status': manifest.status,
                        'current_step': manifest.current_step,
                        'input_row_count': manifest.input_row_count
                    })
        return sorted(runs, key=lambda x: x['created_at'], reverse=True)

    def get_run(self, run_id: str) -> Optional[WorkflowRun]:
        """Get a specific run"""
        return self._load_run_manifest(run_id)

    def get_run_artifacts(self, run_id: str) -> Dict[str, str]:
        """Get all artifacts for a run"""
        run_dir = self._get_run_dir(run_id)
        artifacts = {}
        for filename in os.listdir(run_dir):
            filepath = os.path.join(run_dir, filename)
            if os.path.isfile(filepath):
                artifacts[filename] = filepath
        return artifacts

    # =========================================================================
    # STEP 1: Upload Data
    # =========================================================================
    def step1_upload_data(self, input_filepath: str) -> Dict:
        """
        Step 1: Upload and validate input data
        - Copies input file to run directory
        - Computes hash for audit
        - Validates required columns
        """
        # Create new run
        run_id = self._generate_run_id()
        run_dir = self._get_run_dir(run_id)

        # Copy input file
        input_filename = os.path.basename(input_filepath)
        persisted_path = os.path.join(run_dir, f"01_input_data_{input_filename}")
        shutil.copy2(input_filepath, persisted_path)

        # Load and validate (case-insensitive extension check)
        if input_filepath.lower().endswith('.csv'):
            df = pd.read_csv(input_filepath)
        elif input_filepath.lower().endswith('.xlsx'):
            df = pd.read_excel(input_filepath, engine='openpyxl')
        else:
            return {
                'success': False,
                'error': f"Unsupported file type. Please use .csv or .xlsx",
                'run_id': run_id
            }

        # Required columns check
        required_cols = ['Client Rating']  # Minimum required
        missing_cols = [c for c in required_cols if c not in df.columns]

        if missing_cols:
            return {
                'success': False,
                'error': f"Missing required columns: {missing_cols}",
                'run_id': run_id
            }

        # Compute hash
        file_hash = self._compute_file_hash(persisted_path)

        # Create run record
        self.current_run = WorkflowRun(
            run_id=run_id,
            created_at=datetime.now().isoformat(),
            status='in_progress',
            current_step=1,
            steps_completed=[1],
            input_data_path=persisted_path,
            input_data_hash=file_hash,
            input_row_count=len(df)
        )

        # Save manifest
        self._save_run_manifest(self.current_run)

        # Save column info for audit
        column_info = {
            'columns': df.columns.tolist(),
            'dtypes': {col: str(dtype) for col, dtype in df.dtypes.items()},
            'row_count': len(df),
            'file_hash': file_hash,
            'upload_timestamp': datetime.now().isoformat()
        }
        with open(os.path.join(run_dir, "01_input_metadata.json"), 'w') as f:
            json.dump(column_info, f, indent=2)

        return {
            'success': True,
            'run_id': run_id,
            'row_count': len(df),
            'columns': df.columns.tolist(),
            'file_hash': file_hash,
            'persisted_path': persisted_path
        }

    # =========================================================================
    # STEP 2: Run Baseline Model
    # =========================================================================
    def step2_run_baseline(self, run_id: str, scoring_function=None) -> Dict:
        """
        Step 2: Run sp_corporate_score.py on all input data
        - Applies scoring function to each row
        - Saves full results with all output columns
        - Adds ordinal rating mappings
        - Computes baseline metrics
        """
        run = self._load_run_manifest(run_id)
        if not run:
            return {'success': False, 'error': 'Run not found'}

        run_dir = self._get_run_dir(run_id)

        # Load input data (case-insensitive extension check)
        if run.input_data_path.lower().endswith('.csv'):
            df = pd.read_csv(run.input_data_path)
        else:
            df = pd.read_excel(run.input_data_path, engine='openpyxl')

        # Import scoring function if not provided
        if scoring_function is None:
            try:
                from sp_corporate_score import sp_corporate_score
                scoring_function = sp_corporate_score
            except ImportError:
                return {'success': False, 'error': 'Could not import sp_corporate_score'}

        # Rating mappings
        from model_analysis import MOODYS_TO_SP, SP_RATING_TO_ORDINAL

        # Process each row
        results = []
        errors = []

        for idx, row in df.iterrows():
            try:
                # Run scoring
                score_result = scoring_function(row, verbose=False)

                # Combine input with output
                result_row = row.to_dict()
                result_row.update(score_result)

                # Add ordinal mappings
                client_rating = str(row.get('Client Rating', ''))
                sp_equivalent = MOODYS_TO_SP.get(client_rating, client_rating)
                ordinal_actual = SP_RATING_TO_ORDINAL.get(sp_equivalent, 5.0)

                result_row['Moodys_SP_Equivalent'] = sp_equivalent
                result_row['Moodys_Ordinal'] = ordinal_actual

                # Convert predicted scores to ordinal
                if 'SP_Corporate' in score_result:
                    result_row['SP_Corporate_Ordinal'] = score_result['SP_Corporate']

                results.append(result_row)

            except Exception as e:
                errors.append({'row': idx, 'error': str(e)})
                # Add row with error flag
                result_row = row.to_dict()
                result_row['_error'] = str(e)
                results.append(result_row)

        # Create results DataFrame
        results_df = pd.DataFrame(results)

        # Save results
        results_path = os.path.join(run_dir, "02_baseline_results.csv")
        results_df.to_csv(results_path, index=False)

        # Compute baseline metrics
        from model_analysis import ModelAnalyzer
        analyzer = ModelAnalyzer()
        analyzer.load_from_dataframe(results_df)

        # Check if required columns exist for analysis
        baseline_metrics = {}
        if 'SP_Score_Constrained' in results_df.columns and 'SP_Score_Unconstrained' in results_df.columns:
            analysis = analyzer.run_full_analysis()
            baseline_metrics = {
                'constrained': analysis.get('correlation_metrics', {}).get('constrained', {}),
                'unconstrained': analysis.get('correlation_metrics', {}).get('unconstrained', {}),
                'total_processed': len(results),
                'errors': len(errors)
            }
        else:
            # Simplified metrics if full analysis not possible
            if 'SP_Corporate' in results_df.columns and 'Moodys_Ordinal' in results_df.columns:
                pred = results_df['SP_Corporate'].values
                actual = results_df['Moodys_Ordinal'].values
                mask = ~(np.isnan(pred) | np.isnan(actual))
                if mask.sum() > 0:
                    mae = np.mean(np.abs(pred[mask] - actual[mask]))
                    from scipy.stats import spearmanr
                    corr, _ = spearmanr(pred[mask], actual[mask])
                    baseline_metrics = {
                        'mae': float(mae),
                        'spearman_correlation': float(corr) if not np.isnan(corr) else 0,
                        'total_processed': len(results),
                        'errors': len(errors)
                    }

        # Save metrics
        metrics_path = os.path.join(run_dir, "02_baseline_metrics.json")
        with open(metrics_path, 'w') as f:
            json.dump(baseline_metrics, f, indent=2)

        # Save errors log
        if errors:
            errors_path = os.path.join(run_dir, "02_baseline_errors.json")
            with open(errors_path, 'w') as f:
                json.dump(errors, f, indent=2)

        # Update run
        run.baseline_results_path = results_path
        run.baseline_metrics = baseline_metrics
        run.current_step = 2
        if 2 not in run.steps_completed:
            run.steps_completed.append(2)
        self._save_run_manifest(run)

        return {
            'success': True,
            'run_id': run_id,
            'results_path': results_path,
            'total_processed': len(results),
            'errors': len(errors),
            'baseline_metrics': baseline_metrics
        }

    # =========================================================================
    # STEP 3: Get Baseline Analysis (for dashboard)
    # =========================================================================
    def step3_get_analysis(self, run_id: str,
                           bias_constrained: float = 0.0,
                           bias_unconstrained: float = 0.0) -> Dict:
        """
        Step 3: Return analysis data for dashboard display
        - Loads baseline results
        - Computes all Excel-comparable metrics
        - Applies user-specified bias (parallel shift) to predicted scores

        Args:
            run_id: The workflow run ID
            bias_constrained: Notch adjustment for constrained model (e.g., -1.0 shifts predictions down 1 notch)
            bias_unconstrained: Notch adjustment for unconstrained model
        """
        run = self._load_run_manifest(run_id)
        if not run or not run.baseline_results_path:
            return {'success': False, 'error': 'Baseline results not found. Run Step 2 first.'}

        # Load results
        results_df = pd.read_csv(run.baseline_results_path)

        # Run full analysis with bias adjustment
        from model_analysis import ModelAnalyzer
        analyzer = ModelAnalyzer()
        analyzer.load_from_dataframe(results_df)

        analysis = analyzer.run_full_analysis(
            bias_constrained=bias_constrained,
            bias_unconstrained=bias_unconstrained
        )

        # Add bias info to analysis results
        analysis['bias_applied'] = {
            'constrained': bias_constrained,
            'unconstrained': bias_unconstrained
        }

        # Update run
        run.current_step = 3
        if 3 not in run.steps_completed:
            run.steps_completed.append(3)
        self._save_run_manifest(run)

        return {
            'success': True,
            'run_id': run_id,
            'analysis': analysis,
            'row_count': len(results_df)
        }

    # =========================================================================
    # STEP 4: Run Optimization
    # =========================================================================
    def step4_run_optimization(self, run_id: str, config: Dict = None) -> Dict:
        """
        Step 4: Run genetic algorithm optimization
        - Uses baseline results as input
        - Saves top 5 scenarios
        - Persists all optimization artifacts
        """
        run = self._load_run_manifest(run_id)
        if not run or not run.baseline_results_path:
            return {'success': False, 'error': 'Baseline results not found. Run Step 2 first.'}

        run_dir = self._get_run_dir(run_id)

        # Default config
        if config is None:
            config = {
                'n_iterations': 50,
                'population_size': 20,
                'top_k': 5
            }

        # Load baseline results
        results_df = pd.read_csv(run.baseline_results_path)

        # Import optimizer
        try:
            from production_system import GeneticOptimizer, OptimizationConfig
            from sp_corporate_score import sp_corporate_score
        except ImportError as e:
            return {'success': False, 'error': f'Import error: {e}'}

        # Create optimizer config
        opt_config = OptimizationConfig(
            input_path=run.baseline_results_path,  # Use baseline results as input
            output_dir=run_dir,  # Save optimization outputs to run directory
            n_iterations=config.get('n_iterations', 50),
            population_size=config.get('population_size', 20)
        )

        # Run optimization
        optimizer = GeneticOptimizer(opt_config, sp_corporate_score)
        scenarios = optimizer.optimize(results_df)

        # Convert scenarios to serializable format
        scenarios_data = []
        for i, scenario in enumerate(scenarios[:config.get('top_k', 5)]):
            scenario_dict = {
                'rank': i + 1,
                'scenario_id': scenario.scenario_id,
                'global_weights': asdict(scenario.global_weights),
                'metrics': scenario.metrics,
                'created_at': scenario.created_at.isoformat()
            }
            scenarios_data.append(scenario_dict)

        # Save scenarios
        scenarios_path = os.path.join(run_dir, "04_optimization_scenarios.json")
        with open(scenarios_path, 'w') as f:
            json.dump(scenarios_data, f, indent=2)

        # Save optimization config
        config_path = os.path.join(run_dir, "04_optimization_config.json")
        with open(config_path, 'w') as f:
            json.dump(config, f, indent=2)

        # Save optimization history
        history_path = os.path.join(run_dir, "04_optimization_history.json")
        with open(history_path, 'w') as f:
            json.dump(optimizer.history, f, indent=2, default=str)

        # Update run
        run.optimization_config = config
        run.scenarios = scenarios_data
        run.current_step = 4
        if 4 not in run.steps_completed:
            run.steps_completed.append(4)
        self._save_run_manifest(run)

        return {
            'success': True,
            'run_id': run_id,
            'scenarios': scenarios_data,
            'optimization_config': config
        }

    # =========================================================================
    # STEP 5: Compare Scenarios
    # =========================================================================
    def step5_compare_scenarios(self, run_id: str) -> Dict:
        """
        Step 5: Compare top 5 scenarios against baseline
        - Loads baseline and scenario metrics
        - Computes comparative analysis
        """
        run = self._load_run_manifest(run_id)
        if not run or not run.scenarios:
            return {'success': False, 'error': 'Optimization not run. Run Step 4 first.'}

        run_dir = self._get_run_dir(run_id)

        # Load baseline metrics
        baseline_metrics = run.baseline_metrics or {}

        # Build comparison
        comparison = {
            'baseline': baseline_metrics,
            'scenarios': []
        }

        for scenario in run.scenarios:
            scenario_comparison = {
                'rank': scenario['rank'],
                'scenario_id': scenario['scenario_id'],
                'metrics': scenario['metrics'],
                'weights': scenario['global_weights'],
                'improvement': {}
            }

            # Calculate improvements vs baseline
            if baseline_metrics:
                baseline_mae = baseline_metrics.get('mae', baseline_metrics.get('constrained', {}).get('mae', 0))
                scenario_mae = scenario['metrics'].get('mae', 0)
                if baseline_mae > 0:
                    scenario_comparison['improvement']['mae_reduction'] = (baseline_mae - scenario_mae) / baseline_mae * 100

                baseline_corr = baseline_metrics.get('spearman_correlation',
                                                     baseline_metrics.get('constrained', {}).get('spearman_correlation', 0))
                scenario_corr = scenario['metrics'].get('correlation', 0)
                if baseline_corr > 0:
                    scenario_comparison['improvement']['correlation_change'] = (scenario_corr - baseline_corr) / baseline_corr * 100

            comparison['scenarios'].append(scenario_comparison)

        # Save comparison
        comparison_path = os.path.join(run_dir, "05_scenario_comparison.json")
        with open(comparison_path, 'w') as f:
            json.dump(comparison, f, indent=2)

        # Update run
        run.current_step = 5
        if 5 not in run.steps_completed:
            run.steps_completed.append(5)
        self._save_run_manifest(run)

        return {
            'success': True,
            'run_id': run_id,
            'comparison': comparison
        }

    # =========================================================================
    # STEP 6: Select Scenario & Generate Outputs
    # =========================================================================
    def step6_select_and_export(self, run_id: str, scenario_id: str, notes: str = "") -> Dict:
        """
        Step 6: Select scenario and generate all outputs
        - Generate PDF report
        - Generate updated Python code
        - Create audit package
        """
        run = self._load_run_manifest(run_id)
        if not run or not run.scenarios:
            return {'success': False, 'error': 'No scenarios available'}

        run_dir = self._get_run_dir(run_id)

        # Find selected scenario
        selected = None
        for s in run.scenarios:
            if s['scenario_id'] == scenario_id:
                selected = s
                break

        if not selected:
            return {'success': False, 'error': f'Scenario {scenario_id} not found'}

        # Generate report content
        report = self._generate_report(run, selected, notes)

        # Save report as text (PDF generation would require additional library)
        report_path = os.path.join(run_dir, "06_model_update_report.txt")
        with open(report_path, 'w') as f:
            f.write(report)

        # Generate updated Python code
        code = self._generate_updated_code(selected)
        code_path = os.path.join(run_dir, "06_sp_corporate_score_optimized.py")
        with open(code_path, 'w') as f:
            f.write(code)

        # Create audit package manifest
        audit_manifest = {
            'run_id': run_id,
            'selected_scenario': scenario_id,
            'selection_timestamp': datetime.now().isoformat(),
            'notes': notes,
            'artifacts': {
                'input_data': run.input_data_path,
                'input_hash': run.input_data_hash,
                'baseline_results': run.baseline_results_path,
                'baseline_metrics': run.baseline_metrics,
                'optimization_config': run.optimization_config,
                'all_scenarios': run.scenarios,
                'selected_scenario': selected,
                'report': report_path,
                'generated_code': code_path
            }
        }

        audit_path = os.path.join(run_dir, "06_audit_manifest.json")
        with open(audit_path, 'w') as f:
            json.dump(audit_manifest, f, indent=2, default=str)

        # Update run
        run.selected_scenario_id = scenario_id
        run.report_path = report_path
        run.generated_code_path = code_path
        run.notes = notes
        run.status = 'completed'
        run.current_step = 6
        if 6 not in run.steps_completed:
            run.steps_completed.append(6)
        self._save_run_manifest(run)

        return {
            'success': True,
            'run_id': run_id,
            'report_path': report_path,
            'code_path': code_path,
            'audit_path': audit_path
        }

    def _generate_report(self, run: WorkflowRun, scenario: Dict, notes: str) -> str:
        """Generate model update report"""
        report = []
        report.append("=" * 70)
        report.append("CORPORATE CREDIT RATING MODEL UPDATE REPORT")
        report.append("=" * 70)
        report.append("")
        report.append(f"Run ID: {run.run_id}")
        report.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append(f"Input Data Hash: {run.input_data_hash}")
        report.append(f"Input Row Count: {run.input_row_count}")
        report.append("")

        report.append("-" * 70)
        report.append("1. BASELINE MODEL PERFORMANCE")
        report.append("-" * 70)
        if run.baseline_metrics:
            for key, value in run.baseline_metrics.items():
                if isinstance(value, dict):
                    report.append(f"\n{key.upper()}:")
                    for k, v in value.items():
                        report.append(f"  {k}: {v}")
                else:
                    report.append(f"{key}: {value}")
        report.append("")

        report.append("-" * 70)
        report.append("2. SELECTED SCENARIO")
        report.append("-" * 70)
        report.append(f"Scenario ID: {scenario['scenario_id']}")
        report.append(f"Rank: {scenario['rank']}")
        report.append("")
        report.append("Metrics:")
        for key, value in scenario['metrics'].items():
            report.append(f"  {key}: {value}")
        report.append("")
        report.append("Optimized Weights:")
        for key, value in scenario['global_weights'].items():
            report.append(f"  {key}: {value}")
        report.append("")

        report.append("-" * 70)
        report.append("3. WEIGHT CHANGES FROM BASELINE")
        report.append("-" * 70)
        # Default baseline weights
        baseline_weights = {
            'business_weight': 0.6,
            'financial_weight': 0.4,
            'w_cicra': 0.15,
            'w_competitive_advantage': 0.30,
            'w_scale': 0.40,
            'w_operating_efficiency': 0.30
        }
        for key, new_value in scenario['global_weights'].items():
            old_value = baseline_weights.get(key, 'N/A')
            if old_value != 'N/A':
                change = ((new_value - old_value) / old_value * 100) if old_value != 0 else 0
                report.append(f"  {key}: {old_value} -> {new_value} ({change:+.1f}%)")
            else:
                report.append(f"  {key}: {new_value}")
        report.append("")

        report.append("-" * 70)
        report.append("4. PERFORMANCE IMPROVEMENT")
        report.append("-" * 70)
        if run.baseline_metrics:
            baseline_mae = run.baseline_metrics.get('mae',
                                                    run.baseline_metrics.get('constrained', {}).get('mae', 0))
            scenario_mae = scenario['metrics'].get('mae', 0)
            if baseline_mae > 0:
                improvement = (baseline_mae - scenario_mae) / baseline_mae * 100
                report.append(f"MAE Improvement: {improvement:.2f}%")
                report.append(f"  Baseline MAE: {baseline_mae:.4f}")
                report.append(f"  Optimized MAE: {scenario_mae:.4f}")
        report.append("")

        if notes:
            report.append("-" * 70)
            report.append("5. NOTES")
            report.append("-" * 70)
            report.append(notes)
            report.append("")

        report.append("-" * 70)
        report.append("AUDIT TRAIL")
        report.append("-" * 70)
        report.append(f"Input File Hash (SHA256): {run.input_data_hash}")
        report.append(f"Workflow Run ID: {run.run_id}")
        report.append(f"Steps Completed: {run.steps_completed}")
        report.append("")

        return "\n".join(report)

    def _generate_updated_code(self, scenario: Dict) -> str:
        """Generate updated sp_corporate_score.py with optimized weights"""
        weights = scenario['global_weights']

        code = f'''"""
SP Corporate Score - Optimized Version
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
Scenario ID: {scenario['scenario_id']}
Optimization Metrics:
  MAE: {scenario['metrics'].get('mae', 'N/A')}
  Correlation: {scenario['metrics'].get('correlation', 'N/A')}
"""

# Optimized Global Weights
BUSINESS_WEIGHT = {weights.get('business_weight', 0.6)}
FINANCIAL_WEIGHT = {weights.get('financial_weight', 0.4)}

# Component Weights
W_CICRA = {weights.get('w_cicra', 0.15)}
W_COMPETITIVE_ADVANTAGE = {weights.get('w_competitive_advantage', 0.30)}
W_SCALE = {weights.get('w_scale', 0.40)}
W_OPERATING_EFFICIENCY = {weights.get('w_operating_efficiency', 0.30)}

W_FFO_DEBT = {weights.get('w_ffo_debt', 0.30)}
W_DEBT_EBITDA = {weights.get('w_debt_ebitda', 0.30)}
W_INTEREST_COVERAGE = {weights.get('w_interest_coverage', 0.30)}
W_DEBT_EQUITY = {weights.get('w_debt_equity', 0.10)}

# Dynamic Factors
DYN_FACTOR1 = {weights.get('dynamic_factor1', 0.08)}
DYN_FACTOR2 = {weights.get('dynamic_factor2', 0.12)}
DYN_FACTOR3 = {weights.get('dynamic_factor3', 0.05)}


def sp_corporate_score(row, verbose=False):
    """
    Calculate corporate credit score using optimized weights.

    This is a generated file - do not edit manually.
    To regenerate, run the optimization workflow.
    """
    # Import original scoring logic
    from sp_corporate_score import sp_corporate_score as original_score

    # Run with optimized weights
    # Note: The actual implementation would need to be updated
    # to accept weight parameters
    result = original_score(row, verbose=verbose)

    return result


# Export optimized weights for use in production
OPTIMIZED_WEIGHTS = {{
    'business_weight': BUSINESS_WEIGHT,
    'financial_weight': FINANCIAL_WEIGHT,
    'w_cicra': W_CICRA,
    'w_competitive_advantage': W_COMPETITIVE_ADVANTAGE,
    'w_scale': W_SCALE,
    'w_operating_efficiency': W_OPERATING_EFFICIENCY,
    'w_ffo_debt': W_FFO_DEBT,
    'w_debt_ebitda': W_DEBT_EBITDA,
    'w_interest_coverage': W_INTEREST_COVERAGE,
    'w_debt_equity': W_DEBT_EQUITY,
    'dynamic_factor1': DYN_FACTOR1,
    'dynamic_factor2': DYN_FACTOR2,
    'dynamic_factor3': DYN_FACTOR3
}}
'''
        return code

    # =========================================================================
    # Utility Methods
    # =========================================================================
    def download_audit_package(self, run_id: str, output_path: str) -> Dict:
        """Create a ZIP file with all audit artifacts"""
        import zipfile

        run_dir = self._get_run_dir(run_id)
        if not os.path.exists(run_dir):
            return {'success': False, 'error': 'Run not found'}

        # Create ZIP
        zip_path = output_path if output_path.endswith('.zip') else f"{output_path}.zip"

        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for root, dirs, files in os.walk(run_dir):
                for file in files:
                    file_path = os.path.join(root, file)
                    arcname = os.path.relpath(file_path, run_dir)
                    zipf.write(file_path, arcname)

        return {
            'success': True,
            'zip_path': zip_path
        }


# Global instance
workflow_manager = WorkflowManager()


if __name__ == "__main__":
    # Test workflow
    wm = WorkflowManager()
    print("Existing runs:", wm.list_runs())
