"""
Model Analysis Module
Replicates the Excel-based analysis for credit rating model validation
"""

import pandas as pd
import numpy as np
from scipy import stats
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
import json
import os
import config

# Rating Scale Mappings (from Lookups sheet)
SP_RATING_TO_ORDINAL = {
    'AAA': 0.5, 'AA+': 1.0, 'AA': 1.5, 'AA-': 2.0,
    'A+': 2.5, 'A': 3.0, 'A-': 3.5,
    'BBB+': 4.0, 'BBB': 4.5, 'BBB-': 5.0,
    'BB+': 5.5, 'BB': 6.0, 'BB-': 6.5,
    'B+': 7.0, 'B': 7.5, 'B-': 8.0,
    'CCC+': 8.5, 'CCC': 9.0, '<CCC (Caa-C)': 9.5,
    # Keep old key for backward compatibility
    'Lower than CCC': 9.5
}

MOODYS_TO_SP = {
    'Aaa': 'AAA', 'Aa1': 'AA+', 'Aa2': 'AA', 'Aa3': 'AA-', '(P)Aa3': 'AA-',
    'A1': 'A+', '(P)A1': 'A+', 'A2': 'A', '(P)A2': 'A', 'A3': 'A-', '(P)A3': 'A-',
    'Baa1': 'BBB+', '(P)Baa1': 'BBB+', 'Baa2': 'BBB', '(P)Baa2': 'BBB',
    'Baa3': 'BBB-', '(P)Baa3': 'BBB-',
    'Ba1': 'BB+', '(P)Ba1': 'BB+', 'Ba2': 'BB', 'Ba3': 'BB-',
    'B1': 'B+', 'B2': 'B', 'B3': 'B-', '(P)B3': 'B-',
    'Caa1': 'CCC+', 'Caa2': 'CCC', 'Caa3': '<CCC (Caa-C)',
    'Ca': '<CCC (Caa-C)', 'C': '<CCC (Caa-C)'
}

# Build reverse mapping, preferring the new label for 9.5
ORDINAL_TO_SP = {}
for rating, ordinal in SP_RATING_TO_ORDINAL.items():
    # Skip the old "Lower than CCC" label in favor of the new one
    if rating == 'Lower than CCC':
        continue
    ORDINAL_TO_SP[ordinal] = rating

# RN Scaling Matrix (from Excel)
RN_SCALING_MATRIX = {
    1.0: {1: 1, 1.5: 1, 2: 1, 2.5: 1.5, 3: 2, 3.5: 2.5, 4: 4, 4.5: 4.5, 5: 5, 5.5: 5.5, 6: 6, 6.5: 6.5, 7: 7, 7.5: 7.5, 8: 8, 8.5: 8.5, 9: 9, 9.5: 9.5, 10: 10},
    1.5: {1: 1, 1.5: 1, 2: 1.5, 2.5: 2, 3: 2.5, 3.5: 3, 4: 4, 4.5: 4.5, 5: 5, 5.5: 5.5, 6: 6, 6.5: 6.5, 7: 7, 7.5: 7.5, 8: 8, 8.5: 8.5, 9: 9, 9.5: 9.5, 10: 10},
    2.0: {1: 1, 1.5: 1.5, 2: 1.5, 2.5: 2, 3: 2.5, 3.5: 3, 4: 4, 4.5: 4.5, 5: 5, 5.5: 5.5, 6: 6, 6.5: 6.5, 7: 7, 7.5: 7.5, 8: 8, 8.5: 8.5, 9: 9, 9.5: 9.5, 10: 10},
    2.5: {1: 1.5, 1.5: 2, 2: 2, 2.5: 2.5, 3: 3, 3.5: 3.5, 4: 4.5, 4.5: 5, 5: 5.5, 5.5: 5.5, 6: 6, 6.5: 6.5, 7: 7, 7.5: 7.5, 8: 8, 8.5: 8.5, 9: 9, 9.5: 9.5, 10: 10},
    3.0: {1: 2, 1.5: 2, 2: 2.5, 2.5: 2.5, 3: 3, 3.5: 3.5, 4: 4.5, 4.5: 5, 5: 5.5, 5.5: 5.5, 6: 6, 6.5: 6.5, 7: 7, 7.5: 7.5, 8: 8, 8.5: 8.5, 9: 9, 9.5: 9.5, 10: 10},
    3.5: {1: 2.5, 1.5: 2.5, 2: 2.5, 2.5: 3, 3: 3.5, 3.5: 4, 4: 5, 4.5: 5.5, 5: 5.5, 5.5: 5.5, 6: 6, 6.5: 6.5, 7: 7, 7.5: 7.5, 8: 8, 8.5: 8.5, 9: 9, 9.5: 9.5, 10: 10},
    4.0: {1: 2.5, 1.5: 3, 2: 3, 2.5: 3.5, 3: 4, 3.5: 4.5, 4: 5, 4.5: 5.5, 5: 5.5, 5.5: 5.5, 6: 6, 6.5: 6.5, 7: 7, 7.5: 7.5, 8: 8, 8.5: 8.5, 9: 9, 9.5: 9.5, 10: 10},
    4.5: {1: 3, 1.5: 3.5, 2: 3.5, 2.5: 4, 3: 4.5, 3.5: 5, 4: 5.5, 4.5: 6, 5: 6, 5.5: 6, 6: 6.5, 6.5: 6.5, 7: 7, 7.5: 7.5, 8: 8, 8.5: 8.5, 9: 9, 9.5: 9.5, 10: 10},
    5.0: {1: 3, 1.5: 3.5, 2: 3.5, 2.5: 4, 3: 4.5, 3.5: 5, 4: 5.5, 4.5: 6, 5: 6, 5.5: 6, 6: 6.5, 6.5: 6.5, 7: 7, 7.5: 7.5, 8: 8, 8.5: 8.5, 9: 9, 9.5: 9.5, 10: 10},
    5.5: {1: 3.5, 1.5: 4, 2: 4, 2.5: 4.5, 3: 5, 3.5: 5.5, 4: 6, 4.5: 6.5, 5: 6.5, 5.5: 6.5, 6: 7, 6.5: 7, 7: 7.5, 7.5: 8, 8: 8, 8.5: 8.5, 9: 9, 9.5: 9.5, 10: 10},
    6.0: {1: 4, 1.5: 4.5, 2: 5, 2.5: 5, 3: 5.5, 3.5: 6, 4: 6.5, 4.5: 7, 5: 7, 5.5: 7, 6: 7, 6.5: 7, 7: 7.5, 7.5: 8, 8: 8, 8.5: 8.5, 9: 9, 9.5: 9.5, 10: 10},
    6.5: {1: 4.5, 1.5: 5, 2: 5, 2.5: 5.5, 3: 6, 3.5: 6, 4: 6.5, 4.5: 7, 5: 7, 5.5: 7, 6: 7, 6.5: 7, 7: 7.5, 7.5: 8, 8: 8, 8.5: 8.5, 9: 9, 9.5: 9.5, 10: 10},
    7.0: {1: 5, 1.5: 5.5, 2: 5.5, 2.5: 6, 3: 6.5, 3.5: 6.5, 4: 7, 4.5: 7.5, 5: 7.5, 5.5: 7.5, 6: 7.5, 6.5: 7.5, 7: 7.5, 7.5: 8, 8: 8, 8.5: 8.5, 9: 9, 9.5: 9.5, 10: 10},
    7.5: {1: 5.5, 1.5: 6, 2: 6, 2.5: 6.5, 3: 7, 3.5: 7, 4: 7.5, 4.5: 8, 5: 8, 5.5: 8, 6: 8, 6.5: 8, 7: 8, 7.5: 8, 8: 8.5, 8.5: 8.5, 9: 9, 9.5: 9.5, 10: 10},
    8.0: {1: 6, 1.5: 6.5, 2: 6.5, 2.5: 7, 3: 7.5, 3.5: 7.5, 4: 8, 4.5: 8.5, 5: 8.5, 5.5: 8.5, 6: 8.5, 6.5: 8.5, 7: 8.5, 7.5: 8.5, 8: 8.5, 8.5: 9, 9: 9, 9.5: 9.5, 10: 10},
    8.5: {1: 6.5, 1.5: 7, 2: 7, 2.5: 7.5, 3: 8, 3.5: 8, 4: 8.5, 4.5: 9, 5: 9, 5.5: 9, 6: 9, 6.5: 9, 7: 9, 7.5: 9, 8: 9, 8.5: 9, 9: 9, 9.5: 9.5, 10: 10},
    9.0: {1: 7, 1.5: 7.5, 2: 7.5, 2.5: 8, 3: 8.5, 3.5: 8.5, 4: 9, 4.5: 9.5, 5: 9.5, 5.5: 9.5, 6: 9.5, 6.5: 9.5, 7: 9.5, 7.5: 9.5, 8: 9.5, 8.5: 9.5, 9: 9.5, 9.5: 9.5, 10: 10},
    9.5: {1: 7.5, 1.5: 8, 2: 8, 2.5: 8.5, 3: 9, 3.5: 9, 4: 9.5, 4.5: 10, 5: 10, 5.5: 10, 6: 10, 6.5: 10, 7: 10, 7.5: 10, 8: 10, 8.5: 10, 9: 10, 9.5: 10, 10: 10},
    10.0: {1: 7.5, 1.5: 8.5, 2: 8.5, 2.5: 9, 3: 9.5, 3.5: 9.5, 4: 10, 4.5: 10, 5: 10, 5.5: 10, 6: 10, 6.5: 10, 7: 10, 7.5: 10, 8: 10, 8.5: 10, 9: 10, 9.5: 10, 10: 10}
}

# Rating categories for analysis
RATING_CATEGORIES = ['AAA', 'AA+', 'AA', 'AA-', 'A+', 'A', 'A-', 'BBB+', 'BBB', 'BBB-',
                     'BB+', 'BB', 'BB-', 'B+', 'B', 'B-', 'CCC+', 'CCC', '<CCC (Caa-C)']

ORDINAL_SCALE = [0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0, 5.5, 6.0, 6.5, 7.0, 7.5, 8.0, 8.5, 9.0, 9.5]


@dataclass
class CorrelationMetrics:
    """Correlation and fit metrics"""
    pearson_correlation: float
    spearman_correlation: float
    r_squared: float
    mae: float
    rmse: float
    bias: float
    n_samples: int


@dataclass
class RatioStatistics:
    """Statistics for a ratio by rating category"""
    ratio_name: str
    mean_values: Dict[str, float]
    median_values: Dict[str, float]
    counts: Dict[str, int]
    mean_slope: float
    mean_intercept: float
    mean_r_squared: float
    median_slope: float
    median_intercept: float
    median_r_squared: float


@dataclass
class NotchingDistribution:
    """Distribution of notch differences"""
    notch_counts: Dict[int, int]
    total: int
    mean_notch: float
    std_notch: float


class ModelAnalyzer:
    """
    Comprehensive model analyzer that replicates Excel-based analysis
    """

    def __init__(self):
        self.data: Optional[pd.DataFrame] = None
        self.results_data: Optional[pd.DataFrame] = None

    def load_data(self, filepath: str) -> bool:
        """Load results data from CSV or Excel"""
        try:
            if filepath.endswith('.csv'):
                self.results_data = pd.read_csv(filepath)
            elif filepath.endswith('.xlsx'):
                self.results_data = pd.read_excel(filepath, engine='openpyxl')
            return True
        except Exception as e:
            print(f"Error loading data: {e}")
            return False

    def load_from_dataframe(self, df: pd.DataFrame):
        """Load data from existing DataFrame"""
        self.results_data = df.copy()

    def convert_moodys_to_ordinal(self, rating: str) -> float:
        """Convert Moody's rating to ordinal scale"""
        sp_rating = MOODYS_TO_SP.get(rating, rating)
        return SP_RATING_TO_ORDINAL.get(sp_rating, 5.0)

    def convert_sp_to_ordinal(self, rating: str) -> float:
        """Convert S&P rating to ordinal scale"""
        return SP_RATING_TO_ORDINAL.get(rating, 5.0)

    def ordinal_to_sp_rating(self, ordinal: float) -> str:
        """Convert ordinal score to S&P rating"""
        # Round to nearest 0.5
        rounded = round(ordinal * 2) / 2
        rounded = max(0.5, min(9.5, rounded))
        return ORDINAL_TO_SP.get(rounded, 'BBB')

    def calculate_correlation_metrics(self,
                                      predicted: np.ndarray,
                                      actual: np.ndarray,
                                      bias_adjustment: float = 0.0) -> CorrelationMetrics:
        """Calculate comprehensive correlation metrics"""
        # Remove NaN values
        mask = ~(np.isnan(predicted) | np.isnan(actual))
        pred_clean = predicted[mask] + bias_adjustment
        actual_clean = actual[mask]

        if len(pred_clean) < 2:
            return CorrelationMetrics(0, 0, 0, 0, 0, 0, 0)

        # Pearson correlation
        pearson_corr, _ = stats.pearsonr(pred_clean, actual_clean)

        # Spearman correlation
        spearman_corr, _ = stats.spearmanr(pred_clean, actual_clean)

        # R-squared
        r_squared = pearson_corr ** 2

        # MAE
        mae = np.mean(np.abs(pred_clean - actual_clean))

        # RMSE
        rmse = np.sqrt(np.mean((pred_clean - actual_clean) ** 2))

        # Bias (mean difference)
        bias = np.mean(pred_clean - actual_clean)

        return CorrelationMetrics(
            pearson_correlation=round(pearson_corr, 4),
            spearman_correlation=round(spearman_corr, 4),
            r_squared=round(r_squared, 4),
            mae=round(mae, 4),
            rmse=round(rmse, 4),
            bias=round(bias, 4),
            n_samples=len(pred_clean)
        )

    def calculate_notching_distribution(self,
                                        predicted_ordinal: np.ndarray,
                                        actual_ordinal: np.ndarray) -> NotchingDistribution:
        """Calculate distribution of notch differences (predicted - actual)"""
        # Remove NaN values
        mask = ~(np.isnan(predicted_ordinal) | np.isnan(actual_ordinal))
        pred_clean = predicted_ordinal[mask]
        actual_clean = actual_ordinal[mask]

        # Calculate notch differences (in 0.5 notch increments, converted to full notches)
        notch_diff = (pred_clean - actual_clean) * 2  # Convert to full notches

        # Round to integers
        notch_diff_int = np.round(notch_diff).astype(int)

        # Count distribution
        unique, counts = np.unique(notch_diff_int, return_counts=True)
        notch_counts = dict(zip(unique.tolist(), counts.tolist()))

        return NotchingDistribution(
            notch_counts=notch_counts,
            total=len(notch_diff_int),
            mean_notch=round(np.mean(notch_diff), 4),
            std_notch=round(np.std(notch_diff), 4)
        )

    def calculate_cumulative_notching_accuracy(self,
                                               predicted_ordinal: np.ndarray,
                                               actual_ordinal: np.ndarray) -> Dict:
        """
        Calculate cumulative notching accuracy showing how many ratings fall within
        various notch difference ranges (0, ±0.5, ±1, ±1.5, etc.)

        Returns a dictionary with:
        - notching: The notch boundary (0, 0.5, 1, 1.5, etc.)
        - count: Number of ratings with absolute difference <= notching boundary
        - not_count: Number of ratings with absolute difference > notching boundary
        - calibrated: Total number of valid ratings
        - con_pct: Percentage within boundary (cumulative)
        - not_con_pct: Percentage outside boundary
        - cal_pct: Percentage of calibrated ratings within boundary
        """
        # Remove NaN values
        mask = ~(np.isnan(predicted_ordinal) | np.isnan(actual_ordinal))
        pred_clean = predicted_ordinal[mask]
        actual_clean = actual_ordinal[mask]

        # Calculate absolute notch differences (in 0.5 notch increments)
        notch_diff = np.abs(pred_clean - actual_clean)

        total_calibrated = len(notch_diff)

        # Define notch boundaries to check (0, 0.5, 1, 1.5, ..., 9)
        notch_boundaries = [i * 0.5 for i in range(19)]  # 0 to 9 in 0.5 increments

        results = []
        for boundary in notch_boundaries:
            # Count how many fall within this boundary
            # For boundary 0, count exact matches (difference < 0.25 to account for floating point)
            # For other boundaries, use <= to match cumulative behavior
            if boundary == 0:
                within_count = np.sum(notch_diff < 0.25)  # Exact matches (accounting for floating point)
            else:
                within_count = np.sum(notch_diff <= boundary)

            not_within_count = total_calibrated - within_count

            # Calculate percentages
            con_pct = (within_count / total_calibrated * 100) if total_calibrated > 0 else 0
            not_con_pct = (not_within_count / total_calibrated * 100) if total_calibrated > 0 else 0
            cal_pct = con_pct  # Same as con_pct in this context

            results.append({
                'notching': boundary,
                'con': within_count,
                'not_con': not_within_count,
                'cal': total_calibrated,
                'con_pct': round(con_pct, 2),
                'not_con_pct': round(not_con_pct, 2),
                'cal_pct': round(cal_pct, 2)
            })

        return {
            'cumulative_accuracy': results,
            'total_calibrated': total_calibrated
        }

    def calculate_ratio_statistics(self,
                                   ratio_col: str,
                                   rating_col: str = 'Client Rating',
                                   ratio_name: str = None) -> Optional[RatioStatistics]:
        """Calculate mean and median ratio values by rating category"""
        if self.results_data is None or ratio_col not in self.results_data.columns:
            return None

        ratio_name = ratio_name or ratio_col
        df = self.results_data.copy()

        # Convert ratings to ordinal
        df['Ordinal_Rating'] = df[rating_col].apply(self.convert_moodys_to_ordinal)

        # Calculate statistics by rating
        mean_values = {}
        median_values = {}
        counts = {}

        for rating in RATING_CATEGORIES:
            ordinal = SP_RATING_TO_ORDINAL.get(rating, 5.0)
            mask = df['Ordinal_Rating'] == ordinal
            subset = df.loc[mask, ratio_col].dropna()

            if len(subset) > 0:
                mean_values[rating] = round(subset.mean(), 6)
                median_values[rating] = round(subset.median(), 6)
                counts[rating] = len(subset)
            else:
                mean_values[rating] = None
                median_values[rating] = None
                counts[rating] = 0

        # Calculate regression for mean values
        x_vals = []
        y_mean = []
        y_median = []

        for rating in RATING_CATEGORIES:
            ordinal = SP_RATING_TO_ORDINAL.get(rating, 5.0)
            if mean_values.get(rating) is not None and counts.get(rating, 0) > 0:
                x_vals.append(ordinal)
                y_mean.append(mean_values[rating])
                y_median.append(median_values[rating])

        if len(x_vals) > 2:
            x_arr = np.array(x_vals)
            y_mean_arr = np.array(y_mean)
            y_median_arr = np.array(y_median)

            # Mean regression
            slope_mean, intercept_mean, r_mean, _, _ = stats.linregress(x_arr, y_mean_arr)
            r_sq_mean = r_mean ** 2

            # Median regression
            slope_median, intercept_median, r_median, _, _ = stats.linregress(x_arr, y_median_arr)
            r_sq_median = r_median ** 2
        else:
            slope_mean = intercept_mean = r_sq_mean = 0
            slope_median = intercept_median = r_sq_median = 0

        return RatioStatistics(
            ratio_name=ratio_name,
            mean_values=mean_values,
            median_values=median_values,
            counts=counts,
            mean_slope=round(slope_mean, 6),
            mean_intercept=round(intercept_mean, 6),
            mean_r_squared=round(r_sq_mean, 4),
            median_slope=round(slope_median, 6),
            median_intercept=round(intercept_median, 6),
            median_r_squared=round(r_sq_median, 4)
        )

    def calculate_rating_distribution(self,
                                      predicted_col: str,
                                      actual_col: str = 'Client Rating') -> Dict:
        """Calculate rating distribution comparison"""
        if self.results_data is None:
            return {}

        df = self.results_data.copy()

        # Convert actual ratings to S&P equivalent
        df['Actual_SP'] = df[actual_col].apply(lambda x: MOODYS_TO_SP.get(x, x))

        # Count distributions
        actual_dist = df['Actual_SP'].value_counts()
        predicted_dist = df[predicted_col].value_counts()

        result = {
            'categories': RATING_CATEGORIES,
            'actual': {},
            'predicted': {},
            'actual_pct': {},
            'predicted_pct': {}
        }

        total_actual = len(df)
        total_predicted = df[predicted_col].notna().sum()

        for rating in RATING_CATEGORIES:
            result['actual'][rating] = int(actual_dist.get(rating, 0))
            result['predicted'][rating] = int(predicted_dist.get(rating, 0))
            result['actual_pct'][rating] = round(result['actual'][rating] / total_actual * 100, 2) if total_actual > 0 else 0
            result['predicted_pct'][rating] = round(result['predicted'][rating] / total_predicted * 100, 2) if total_predicted > 0 else 0

        return result

    def calculate_confusion_matrix(self,
                                   predicted_col: str,
                                   actual_col: str = 'Client Rating') -> Dict:
        """Calculate confusion matrix for rating comparison"""
        if self.results_data is None:
            return {}

        df = self.results_data.copy()

        # Convert to ordinal
        df['Actual_Ordinal'] = df[actual_col].apply(self.convert_moodys_to_ordinal)
        df['Predicted_SP'] = df[predicted_col]

        # Create confusion matrix
        matrix = {}
        for actual_rating in RATING_CATEGORIES:
            actual_ord = SP_RATING_TO_ORDINAL.get(actual_rating, 5.0)
            matrix[actual_rating] = {}

            for pred_rating in RATING_CATEGORIES:
                # Count matches
                mask = (df['Actual_Ordinal'] == actual_ord) & (df['Predicted_SP'] == pred_rating)
                matrix[actual_rating][pred_rating] = int(mask.sum())

        return {
            'matrix': matrix,
            'categories': RATING_CATEGORIES
        }

    def run_full_analysis(self, bias_constrained: float = -0.5,
                          bias_unconstrained: float = -0.5) -> Dict:
        """Run complete model analysis matching Excel specification"""
        if self.results_data is None:
            return {'error': 'No data loaded'}

        df = self.results_data.copy()

        # Ensure we have required columns
        required_cols = ['Client Rating', 'SP_Score_Constrained', 'SP_Score_Unconstrained']
        missing = [c for c in required_cols if c not in df.columns]
        if missing:
            return {'error': f'Missing columns: {missing}'}

        # Convert ratings to ordinal
        df['Moodys_Ordinal'] = df['Client Rating'].apply(self.convert_moodys_to_ordinal)

        results = {
            'summary': {
                'total_observations': len(df),
                'date_range': None,
                'unique_entities': df['MoodysID'].nunique() if 'MoodysID' in df.columns else None
            },
            'correlation_metrics': {},
            'notching_distribution': {},
            'cumulative_notching_accuracy': {},
            'rating_distribution': {},
            'ratio_analysis': {},
            'confusion_matrix': {}
        }

        # 1. Correlation Metrics
        # Constrained model
        results['correlation_metrics']['constrained'] = self.calculate_correlation_metrics(
            df['SP_Score_Constrained'].values,
            df['Moodys_Ordinal'].values,
            bias_adjustment=bias_constrained
        ).__dict__

        # Unconstrained model
        results['correlation_metrics']['unconstrained'] = self.calculate_correlation_metrics(
            df['SP_Score_Unconstrained'].values,
            df['Moodys_Ordinal'].values,
            bias_adjustment=bias_unconstrained
        ).__dict__

        # 2. Notching Distribution
        results['notching_distribution']['constrained'] = self.calculate_notching_distribution(
            df['SP_Score_Constrained'].values + bias_constrained,
            df['Moodys_Ordinal'].values
        ).__dict__

        results['notching_distribution']['unconstrained'] = self.calculate_notching_distribution(
            df['SP_Score_Unconstrained'].values + bias_unconstrained,
            df['Moodys_Ordinal'].values
        ).__dict__

        # 2b. Cumulative Notching Accuracy
        results['cumulative_notching_accuracy']['constrained'] = self.calculate_cumulative_notching_accuracy(
            df['SP_Score_Constrained'].values + bias_constrained,
            df['Moodys_Ordinal'].values
        )

        results['cumulative_notching_accuracy']['unconstrained'] = self.calculate_cumulative_notching_accuracy(
            df['SP_Score_Unconstrained'].values + bias_unconstrained,
            df['Moodys_Ordinal'].values
        )

        # 3. Rating Distribution
        df['SP_Rating_Constrained'] = df['SP_Score_Constrained'].apply(self.ordinal_to_sp_rating)
        df['SP_Rating_Unconstrained'] = df['SP_Score_Unconstrained'].apply(self.ordinal_to_sp_rating)

        # Update results_data so helper methods can access new columns
        self.results_data = df

        results['rating_distribution']['constrained'] = self.calculate_rating_distribution(
            'SP_Rating_Constrained', 'Client Rating'
        )
        results['rating_distribution']['unconstrained'] = self.calculate_rating_distribution(
            'SP_Rating_Unconstrained', 'Client Rating'
        )

        # 4. Ratio Analysis (8 core ratios with RN mappings)
        ratio_columns = {
            'Return on Capital Ratio': {
                'score': 'Return on Capital (%)',
                'country_rn': 'Country_RN_ROC',
                'cicra_rn': 'CICRA_RN_ROC'
            },
            'EBITDA Margin Ratio': {
                'score': 'EBITDA Margin (%)',
                'country_rn': 'Country_RN_EBITDA_Margin',
                'cicra_rn': 'CICRA_RN_EBITDA_Margin'
            },
            'Total Equity Input (Million $)': {
                'score': 'Total Equity (Million $)',
                'country_rn': None,
                'cicra_rn': None
            },
            'Revenues Input (Million $)': {
                'score': 'Revenues (Million $)',
                'country_rn': None,
                'cicra_rn': None
            },
            'FFO to Debt Ratio': {
                'score': 'FFO to Debt (%)',
                'country_rn': 'Country_RN_FFO',
                'cicra_rn': 'CICRA_RN_FFO'
            },
            'Debt to EBITDA Ratio': {
                'score': 'Debt to EBITDA (x)',
                'country_rn': 'Country_RN_DebtEBITDA',
                'cicra_rn': 'CICRA_RN_DebtEBITDA'
            },
            'Total Debt to Total Debt plus Total Equity Ratio': {
                'score': 'Total Debt to Total Debt plus Total Equity (%)',
                'country_rn': 'Country_RN_Leverage',
                'cicra_rn': 'CICRA_RN_Leverage'
            },
            'EBITDA Interest Coverage Ratio': {
                'score': 'EBITDA Interest Coverage (x)',
                'country_rn': 'Country_RN_IntCov',
                'cicra_rn': 'CICRA_RN_IntCov'
            }
        }

        for raw_col, mapping in ratio_columns.items():
            score_col = mapping['score']
            country_rn_col = mapping['country_rn']
            cicra_rn_col = mapping['cicra_rn']

            # Original raw values
            if raw_col in df.columns:
                ratio_stats = self.calculate_ratio_statistics(raw_col, 'Client Rating', raw_col)
                if ratio_stats:
                    results['ratio_analysis'][raw_col] = {
                        'raw': ratio_stats.__dict__
                    }

            # Scored/transformed values
            if score_col in df.columns:
                score_stats = self.calculate_ratio_statistics(score_col, 'Client Rating', score_col)
                if score_stats:
                    if raw_col not in results['ratio_analysis']:
                        results['ratio_analysis'][raw_col] = {}
                    results['ratio_analysis'][raw_col]['score'] = score_stats.__dict__

            # Country_RN-mapped values (using country_score for RN lookup)
            if country_rn_col and country_rn_col in df.columns:
                country_rn_stats = self.calculate_ratio_statistics(country_rn_col, 'Client Rating', country_rn_col)
                if country_rn_stats:
                    if raw_col not in results['ratio_analysis']:
                        results['ratio_analysis'][raw_col] = {}
                    results['ratio_analysis'][raw_col]['country_rn'] = country_rn_stats.__dict__

            # CICRA_RN-mapped values (using cicra for RN lookup)
            if cicra_rn_col and cicra_rn_col in df.columns:
                cicra_rn_stats = self.calculate_ratio_statistics(cicra_rn_col, 'Client Rating', cicra_rn_col)
                if cicra_rn_stats:
                    if raw_col not in results['ratio_analysis']:
                        results['ratio_analysis'][raw_col] = {}
                    results['ratio_analysis'][raw_col]['cicra_rn'] = cicra_rn_stats.__dict__

        # 5. Confusion Matrix
        results['confusion_matrix']['constrained'] = self.calculate_confusion_matrix(
            'SP_Rating_Constrained', 'Client Rating'
        )
        results['confusion_matrix']['unconstrained'] = self.calculate_confusion_matrix(
            'SP_Rating_Unconstrained', 'Client Rating'
        )

        return results

    def generate_analysis_report(self) -> str:
        """Generate text-based analysis report"""
        analysis = self.run_full_analysis()

        if 'error' in analysis:
            return f"Error: {analysis['error']}"

        report = []
        report.append("=" * 70)
        report.append("CORPORATE CREDIT RATING MODEL ANALYSIS REPORT")
        report.append("=" * 70)
        report.append("")

        # Summary
        summary = analysis['summary']
        report.append(f"Total Observations: {summary['total_observations']}")
        if summary['unique_entities']:
            report.append(f"Unique Entities: {summary['unique_entities']}")
        report.append("")

        # Correlation Metrics
        report.append("-" * 70)
        report.append("MODEL CORRELATION METRICS")
        report.append("-" * 70)
        report.append("")

        for model_type in ['constrained', 'unconstrained']:
            metrics = analysis['correlation_metrics'][model_type]
            report.append(f"{model_type.upper()} MODEL:")
            report.append(f"  Pearson Correlation: {metrics['pearson_correlation']:.4f}")
            report.append(f"  Spearman Correlation: {metrics['spearman_correlation']:.4f}")
            report.append(f"  R-Squared: {metrics['r_squared']:.4f}")
            report.append(f"  MAE: {metrics['mae']:.4f}")
            report.append(f"  RMSE: {metrics['rmse']:.4f}")
            report.append(f"  Bias: {metrics['bias']:.4f}")
            report.append("")

        # Notching Distribution
        report.append("-" * 70)
        report.append("NOTCHING DISTRIBUTION")
        report.append("-" * 70)
        report.append("")

        for model_type in ['constrained', 'unconstrained']:
            notch = analysis['notching_distribution'][model_type]
            report.append(f"{model_type.upper()} MODEL:")
            report.append(f"  Mean Notch Difference: {notch['mean_notch']:.2f}")
            report.append(f"  Std Dev: {notch['std_notch']:.2f}")
            report.append(f"  Distribution: {dict(sorted(notch['notch_counts'].items()))}")
            report.append("")

        return "\n".join(report)


def analyze_model_output(df: pd.DataFrame) -> Dict:
    """
    Main entry point for model analysis
    Takes a DataFrame with model output and returns comprehensive analysis
    """
    analyzer = ModelAnalyzer()
    analyzer.load_from_dataframe(df)
    return analyzer.run_full_analysis()


if __name__ == "__main__":
    # Test with sample data
    analyzer = ModelAnalyzer()

    # Try to load the results sample from environment configuration
    sample_path = os.path.join(config.ANALYSIS_CONFIG_DIR, "results_sample.csv")
    if os.path.exists(sample_path):
        if analyzer.load_data(sample_path):
            print(analyzer.generate_analysis_report())
