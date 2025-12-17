# STEP 1: AUDIT DATA RANGES SCRIPT
# File: audit_data_ranges.py
# Purpose: Analyze your CSV files to find date ranges and overlaps
# Time to run: 5 minutes
# Output: Shows which dates each file covers + identifies overlap period

import pandas as pd
import os
from datetime import datetime

def audit_csv_ranges(folder_path, csv_files):
    """
    Audit all CSV files to find their date ranges and overlaps
    """
    audit_results = []
    
    print("="*80)
    print("📊 DATA RANGE AUDIT - Finding Date Coverage")
    print("="*80)
    print()
    
    for file_name in csv_files:
        file_path = os.path.join(folder_path, file_name)
        
        try:
            # Try different date column names
            date_cols = ['date', 'DATE', 'Date', 'DATE_COLUMN', 'datetime']
            df = None
            date_col_found = None
            
            for date_col in date_cols:
                try:
                    df = pd.read_csv(file_path, parse_dates=[date_col], nrows=100000)
                    date_col_found = date_col
                    break
                except:
                    continue
            
            if df is None:
                print(f"❌ {file_name}")
                print(f"   ERROR: Could not parse dates")
                print()
                continue
            
            # Get date range
            date_col = date_col_found
            df[date_col] = pd.to_datetime(df[date_col])
            min_date = df[date_col].min()
            max_date = df[date_col].max()
            total_rows = len(df)
            
            # Get frequency
            date_diffs = df[date_col].diff().dropna()
            if len(date_diffs) > 0:
                common_diff = date_diffs.mode()[0]
                if common_diff.days == 1:
                    frequency = "Daily"
                elif common_diff.days == 7:
                    frequency = "Weekly"
                elif common_diff.days >= 28 and common_diff.days <= 31:
                    frequency = "Monthly"
                elif common_diff.days >= 89 and common_diff.days <= 92:
                    frequency = "Quarterly"
                elif common_diff.days >= 364 and common_diff.days <= 366:
                    frequency = "Annual"
                else:
                    frequency = f"Irregular ({common_diff.days} days)"
            else:
                frequency = "Unknown"
            
            # Count NaN
            nan_pct = (df.isnull().sum().sum() / (len(df) * len(df.columns))) * 100
            
            audit_results.append({
                'File': file_name,
                'Start Date': min_date.strftime('%Y-%m-%d'),
                'End Date': max_date.strftime('%Y-%m-%d'),
                'Total Rows': total_rows,
                'Frequency': frequency,
                'NaN %': round(nan_pct, 2)
            })
            
            print(f"✅ {file_name}")
            print(f"   Start: {min_date.strftime('%Y-%m-%d')}")
            print(f"   End:   {max_date.strftime('%Y-%m-%d')}")
            print(f"   Rows:  {total_rows}")
            print(f"   Freq:  {frequency}")
            print(f"   NaN:   {nan_pct:.2f}%")
            print()
            
        except Exception as e:
            print(f"❌ {file_name}")
            print(f"   ERROR: {str(e)}")
            print()
    
    # Summary
    print("="*80)
    print("📍 OVERLAP ANALYSIS - Finding Common Date Range")
    print("="*80)
    print()
    
    if audit_results:
        df_audit = pd.DataFrame(audit_results)
        
        # Find overlapping period
        latest_start = max([pd.to_datetime(d['Start Date']) for d in audit_results])
        earliest_end = min([pd.to_datetime(d['End Date']) for d in audit_results])
        
        print(f"Latest Start Date:  {latest_start.strftime('%Y-%m-%d')}  ← Use as START_DATE")
        print(f"Earliest End Date:  {earliest_end.strftime('%Y-%m-%d')}  ← Use as END_DATE")
        print()
        
        if latest_start <= earliest_end:
            overlap_days = (earliest_end - latest_start).days
            overlap_months = overlap_days / 30.44
            print(f"✅ Overlapping Period: {overlap_days} days ({overlap_months:.1f} months)")
            print()
            print("✅ RECOMMENDATION: Use this overlapping period")
            print(f"   From: {latest_start.strftime('%Y-%m-%d')}")
            print(f"   To:   {earliest_end.strftime('%Y-%m-%d')}")
            print()
            print("📝 NEXT STEP: Copy these dates into merge_datasets_fixed.py")
            print(f"   Line 18: START_DATE = '{latest_start.strftime('%Y-%m-%d')}'")
            print(f"   Line 19: END_DATE = '{earliest_end.strftime('%Y-%m-%d')}'")
        else:
            print(f"❌ NO OVERLAP - Data sources don't have common dates!")
            print()
    
    return audit_results

# ============================================================================
# RUN THE AUDIT
# ============================================================================

if __name__ == "__main__":
    files_to_check = [
        'fred/fred_gdp_growth.csv',
        'fred/fred_unemployment.csv',
        'fred/fred_inflation.csv',
        'fred/fred_industrial_production.csv',
        'fred/fred_sp500.csv',
        'fred_financial/treasury_yield_curve.csv',
        'fred_financial/fred_fed_funds_rate.csv',
        'fred_financial/fred_credit_spread.csv',
        'credit/global_credit_data.csv',
        'kaggle_crisis_labels/kaggle_financial_crisis.csv',
        'kaggle_crisis_labels/europe_crisis_1800_2016.csv',
        'kaggle_crisis_labels/us_indicators_1974_2024.csv',
    ]
    
    results = audit_csv_ranges('crisis_prediction_data', files_to_check)
    
    print()
    print("="*80)
    print("✅ AUDIT COMPLETE")
    print("="*80)
    print()
    print("📋 Summary Table:")
    print()
    df_results = pd.DataFrame(results)
    print(df_results.to_string(index=False))
    print()
    print("⚠️  IMPORTANT: Note the START_DATE and END_DATE values above!")
    print("   These are the dates ALL files have data for (overlap period)")
    print()
    print("🔧 NEXT STEP:")
    print("   1. Open merge_datasets_fixed.py")
    print("   2. Edit lines 18-19 with START_DATE and END_DATE from above")
    print("   3. Save file")
    print("   4. Run: python merge_datasets_fixed.py")
