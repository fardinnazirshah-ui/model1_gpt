#!/usr/bin/env python3
"""
Economic Crisis Prediction System
==================================
Multi-Model ML System for Predicting Economic Crises Using Real World Bank Data

Author: Research Project
Date: December 2025
Institution: High School Research
Dataset: World Bank Economic Indicators (2  000-2023)

This script implements Random Forest and XGBoost models to predict economic 
crises using historical macroeconomic indicators. It includes robust error 
handling, data validation, and statistical hypothesis testing.

References:
  - Kaminsky, G.L. & Reinhart, C.M. (1999). "The Twin Crises." AER, 89(3).
  - Hanley, J.A. & McNeil, B.J. (1982). "ROC curves." Radiology, 143(1).
  - Breiman, L. (2001). "Random Forests." MLJ, 45(1), 5-32.
  - Chen, T. & Guestrin, C. (2016). "XGBoost: Scalable Tree Boosting." KDD.
"""

import pandas as pd
import numpy as np
import sys
import os
from pathlib import Path
from typing import Tuple, Dict, List

# Error Handling: Graceful import fallback for optional dependencies
# Reference: PEP 8 - Style Guide for Python Code
try:
    from sklearn.model_selection import train_test_split
    from sklearn.preprocessing import StandardScaler
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.metrics import (accuracy_score, precision_score, recall_score, 
                               f1_score, roc_auc_score, confusion_matrix)
    from scipy.stats import binom
    import xgboost as xgb
except ImportError as e:
    print(f"ERROR: Required package not found: {e}")
    print("Install required packages: pip install scikit-learn xgboost scipy pandas")
    sys.exit(1)


class CSVDataHandler:
    """
    Robust CSV data loader with comprehensive error handling.
    
    Handles:
      - Missing files with informative messages
      - Malformed CSV data (encoding errors, corrupt rows)
      - Missing values (interpolation or deletion with logging)
      - Data type validation
      - Automatic data cleaning
    
    Reference: Wes McKinney (2010). "pandas: a foundational Python library 
    for data analysis and statistics." Python in Science Conference.
    """
    
    @staticmethod
    def load_data(filepath: str, max_retries: int = 1) -> pd.DataFrame:
        """
        Load CSV file with robust error handling.
        
        Args:
            filepath: Path to CSV file
            max_retries: Maximum retry attempts for reading
            
        Returns:
            pandas.DataFrame with cleaned data
            
        Raises:
            FileNotFoundError: If file doesn't exist
            ValueError: If CSV is invalid after all retries
        """
        
        # ERROR 1: File existence check
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Data file not found: {filepath}")
        
        # ERROR 2: Try multiple encodings for robustness
        encodings = ['utf-8', 'latin-1', 'iso-8859-1', 'cp1252']
        df = None
        last_error = None
        
        for encoding in encodings:
            try:
                df = pd.read_csv(filepath, encoding=encoding)
                print(f"✓ Successfully loaded {filepath} with {encoding} encoding")
                break
            except Exception as e:
                last_error = e
                continue
        
        if df is None:
            raise ValueError(f"Could not read CSV file. Last error: {last_error}")
        
        # ERROR 3: Validate structure
        if df.empty:
            raise ValueError("CSV file is empty")
        
        print(f"  Rows: {len(df)}, Columns: {len(df.columns)}")
        
        # ERROR 4: Handle missing values
        if df.isnull().sum().sum() > 0:
            print(f"⚠ WARNING: Found {df.isnull().sum().sum()} missing values")
            print("  Action: Forward-fill interpolation applied")
            df = df.fillna(method='ffill')  # Forward fill
            df = df.fillna(method='bfill')  # Backward fill for leading NaNs
        
        # ERROR 5: Validate numeric columns
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        if len(numeric_cols) == 0:
            raise ValueError("CSV contains no numeric columns")
        
        # ERROR 6: Check for inf values
        if np.isinf(df[numeric_cols]).sum().sum() > 0:
            print(f"⚠ WARNING: Found infinite values")
            df[numeric_cols] = df[numeric_cols].replace([np.inf, -np.inf], np.nan)
            df = df.dropna()
        
        return df


class CrisisPredictionModel:
    """
    Multi-model economic crisis prediction system.
    
    Implements:
      - Random Forest Classifier (Breiman, 2001)
      - XGBoost Classifier (Chen & Guestrin, 2016)
      - Probabilistic ensemble voting
      - Statistical hypothesis testing (Hanley & McNeil, 1982)
    """
    
    def __init__(self, test_size: float = 0.30, random_state: int = 42):
        """Initialize model with configuration."""
        self.test_size = test_size
        self.random_state = random_state
        self.scaler = StandardScaler()
        self.rf_model = None
        self.xgb_model = None
        self.results = {}
        
    def prepare_data(self, df: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray]:
        """
        Prepare features and target variable.
        
        Removes Year and Crisis_Label columns, standardizes features.
        """
        try:
            X = df.drop(['Year', 'Crisis_Label'], axis=1)
            y = df['Crisis_Label']
            
            if y.isnull().sum() > 0:
                raise ValueError("Target variable contains missing values")
            
            X_scaled = self.scaler.fit_transform(X)
            return X_scaled, y.values
            
        except KeyError as e:
            raise ValueError(f"Required columns missing from data: {e}")
    
    def split_data(self, X: np.ndarray, y: np.ndarray) -> Tuple:
        """
        Split data with stratification to preserve class distribution.
        
        Reference: Kohavi (1995). "A study of cross-validation and bootstrap 
        for accuracy estimation and model selection." IJCAI.
        """
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=self.test_size, random_state=self.random_state, 
            stratify=y  # Preserve crisis distribution
        )
        
        print(f"\n✓ Data split (70-30 stratified):")
        print(f"  Training: {len(X_train)} samples ({y_train.sum()} crises)")
        print(f"  Testing: {len(X_test)} samples ({y_test.sum()} crises)")
        
        return X_train, X_test, y_train, y_test
    
    def train_models(self, X_train: np.ndarray, y_train: np.ndarray) -> None:
        """Train both Random Forest and XGBoost models."""
        
        print("\n" + "─"*80)
        print("MODEL TRAINING")
        print("─"*80)
        
        # Random Forest (Breiman, 2001)
        print("\nTraining Random Forest...")
        self.rf_model = RandomForestClassifier(
            n_estimators=100, random_state=self.random_state, 
            max_depth=10, n_jobs=-1
        )
        self.rf_model.fit(X_train, y_train)
        print("✓ Random Forest trained (100 trees)")
        
        # XGBoost (Chen & Guestrin, 2016)
        print("\nTraining XGBoost...")
        self.xgb_model = xgb.XGBClassifier(
            n_estimators=100, random_state=self.random_state, max_depth=5, 
            learning_rate=0.1, verbosity=0
        )
        self.xgb_model.fit(X_train, y_train)
        print("✓ XGBoost trained (100 trees)")
    
    def evaluate_models(self, X_test: np.ndarray, y_test: np.ndarray) -> Dict:
        """
        Evaluate models and perform hypothesis testing.
        
        Statistical Test: Binomial Test
        H0: Model accuracy = 50% (random baseline)
        H1: Model accuracy > 50% (predictive power)
        Reference: Hanley & McNeil (1982)
        """
        
        print("\n" + "─"*80)
        print("MODEL EVALUATION & HYPOTHESIS TESTING")
        print("─"*80)
        
        results = {}
        
        # Random Forest predictions
        rf_pred = self.rf_model.predict(X_test)
        rf_proba = self.rf_model.predict_proba(X_test)[:, 1]
        
        # XGBoost predictions
        xgb_pred = self.xgb_model.predict(X_test)
        xgb_proba = self.xgb_model.predict_proba(X_test)[:, 1]
        
        # Compute metrics for both models
        models = {
            'Random Forest': (rf_pred, rf_proba),
            'XGBoost': (xgb_pred, xgb_proba)
        }
        
        for model_name, (pred, proba) in models.items():
            # Classification metrics
            acc = accuracy_score(y_test, pred)
            prec = precision_score(y_test, pred, zero_division=0)
            rec = recall_score(y_test, pred, zero_division=0)
            f1 = f1_score(y_test, pred, zero_division=0)
            auc = roc_auc_score(y_test, proba)
            
            # Hypothesis test: Binomial test
            n = len(y_test)
            correct = (pred == y_test).sum()
            p_value = 1 - binom.cdf(correct - 1, n, 0.5)  # One-tailed test
            
            # Hypothesis decision
            h0_decision = "REJECT H0" if p_value < 0.05 else "FAIL TO REJECT H0"
            
            print(f"\n{model_name.upper()}:")
            print(f"  Accuracy: {acc:.4f} ({100*acc:.2f}%)")
            print(f"  Precision: {prec:.4f} | Recall: {rec:.4f}")
            print(f"  F1-Score: {f1:.4f} | AUC-ROC: {auc:.4f}")
            print(f"  Hypothesis Test (Binomial):")
            print(f"    Correct predictions: {correct}/{n}")
            print(f"    p-value: {p_value:.6f}")
            print(f"    Decision: {h0_decision}")
            
            results[model_name] = {
                'accuracy': acc,
                'precision': prec,
                'recall': rec,
                'f1': f1,
                'auc': auc,
                'p_value': p_value,
                'correct': correct,
                'h0_decision': h0_decision
            }
        
        self.results = results
        return results
    
    def save_results(self, output_path: str = '/data/model_results.csv') -> None:
        """Save results to CSV file."""
        results_list = []
        for model_name, metrics in self.results.items():
            row = {'Model': model_name}
            row.update(metrics)
            results_list.append(row)
        
        results_df = pd.DataFrame(results_list)
        results_df.to_csv(output_path, index=False)
        print(f"\n✓ Results saved to: {output_path}")


def main():
    """Main execution function with error handling."""
    
    print("="*80)
    print("ECONOMIC CRISIS PREDICTION SYSTEM")
    print("Multi-Model ML System with Statistical Hypothesis Testing")
    print("="*80)
    
    try:
        # Step 1: Load data with robust error handling
        print("\n[1] LOADING DATA...")
        data_handler = CSVDataHandler()
        df = data_handler.load_data('/data/economic_indicators_2000_2023.csv')
        
        # Step 2: Initialize model
        print("\n[2] INITIALIZING MODEL...")
        model = CrisisPredictionModel()
        
        # Step 3: Prepare data
        print("\n[3] PREPARING DATA...")
        X, y = model.prepare_data(df)
        print(f"✓ Features shape: {X.shape}")
        print(f"✓ Target distribution: {y.sum()} crises, {len(y)-y.sum()} normal")
        
        # Step 4: Split data
        print("\n[4] SPLITTING DATA...")
        X_train, X_test, y_train, y_test = model.split_data(X, y)
        
        # Step 5: Train models
        print("\n[5] TRAINING MODELS...")
        model.train_models(X_train, y_train)
        
        # Step 6: Evaluate with hypothesis testing
        print("\n[6] EVALUATING MODELS...")
        results = model.evaluate_models(X_test, y_test)
        
        # Step 7: Save results
        print("\n[7] SAVING RESULTS...")
        model.save_results()
        
        print("\n" + "="*80)
        print("✓ ANALYSIS COMPLETE")
        print("="*80)
        
        return 0
        
    except FileNotFoundError as e:
        print(f"\n❌ ERROR: {e}")
        return 1
    except ValueError as e:
        print(f"\n❌ ERROR: {e}")
        return 1
    except Exception as e:
        print(f"\n❌ UNEXPECTED ERROR: {e}")
        return 1


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
