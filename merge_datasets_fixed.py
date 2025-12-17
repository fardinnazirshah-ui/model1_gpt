# STEP 2: MERGE DATASETS WITH DATE ALIGNMENT
# File: merge_datasets_fixed.py
# Purpose: Properly merge and resample all CSV files to create training data
# Time to run: 5 minutes
# Output: crisis_prediction_training_data_FIXED.csv (ready for model)
# IMPORTANT: Edit lines 18-19 with dates from audit_data_ranges.py output!

import pandas as pd
import numpy as np
from datetime import datetime
import os
import warnings
warnings.filterwarnings('ignore')

print("="*80)
print("🔧 CRISIS PREDICTION MODEL - DATA MERGE WITH DATE ALIGNMENT")
print("="*80)
print()

# ============================================================================
# ⚠️  EDIT THESE DATES - Use output from audit_data_ranges.py
# ============================================================================

START_DATE = '2010-01-01'  # ← CHANGE TO: Latest Start Date from audit output
END_DATE = '2022-12-31'    # ← CHANGE TO: Earliest End Date from audit output
TARGET_FREQUENCY = 'M'     # Monthly (don't change this)

print(f"📅 Target Date Range: {START_DATE} to {END_DATE}")
print(f"📊 Target Frequency: {TARGET_FREQUENCY}ly")
print()

# Create date range for alignment
try:
    date_range = pd.date_range(start=START_DATE, end=END_DATE, freq=TARGET_FREQUENCY)
    master_df = pd.DataFrame({'date': date_range})
    print(f"✅ Created master date range: {len(master_df)} {TARGET_FREQUENCY}ly periods")
except Exception as e:
    print(f"❌ ERROR: Could not create date range: {e}")
    print(f"   Check START_DATE and END_DATE format: YYYY-MM-DD")
    exit()

print()

# ============================================================================
# LOAD AND RESAMPLE DATA
# ============================================================================

print("="*80)
print("📦 LOADING AND RESAMPLING DATA")
print("="*80)
print()

try:
    # 1. GDP GROWTH (Quarterly → Monthly)
    print("1️⃣  Loading GDP Growth (Quarterly → Monthly)...")
    gdp = pd.read_csv('crisis_prediction_data/fred/fred_gdp_growth.csv')
    gdp.columns = ['date', 'gdp_value']
    gdp['date'] = pd.to_datetime(gdp['date'])
    
    # Convert quarterly to monthly by forward filling
    gdp.set_index('date', inplace=True)
    gdp = gdp.reindex(pd.date_range(gdp.index.min(), gdp.index.max(), freq='MS'))
    gdp['gdp_value'] = gdp['gdp_value'].fillna(method='ffill')
    gdp['gdp_value'] = gdp['gdp_value'].fillna(method='bfill')
    gdp = gdp.reset_index()
    gdp.columns = ['date', 'gdp_growth']
    
    print(f"   ✅ Loaded: {len(gdp)} rows")
    print(f"   📅 Range: {gdp['date'].min().strftime('%Y-%m-%d')} to {gdp['date'].max().strftime('%Y-%m-%d')}")
    print()
    
except Exception as e:
    print(f"   ❌ ERROR: {e}")
    print(f"   Check: Does file exist at crisis_prediction_data/fred/fred_gdp_growth.csv?")
    exit()

try:
    # 2. UNEMPLOYMENT (Already Monthly)
    print("2️⃣  Loading Unemployment Rate (Monthly)...")
    unemployment = pd.read_csv('crisis_prediction_data/fred/fred_unemployment.csv')
    unemployment.columns = ['date', 'unemployment']
    unemployment['date'] = pd.to_datetime(unemployment['date'])
    unemployment = unemployment.sort_values('date')
    
    print(f"   ✅ Loaded: {len(unemployment)} rows")
    print(f"   📅 Range: {unemployment['date'].min().strftime('%Y-%m-%d')} to {unemployment['date'].max().strftime('%Y-%m-%d')}")
    print()
    
except Exception as e:
    print(f"   ❌ ERROR: {e}")
    exit()

try:
    # 3. INFLATION (Monthly → Calculate YoY change)
    print("3️⃣  Loading CPI and calculating Inflation...")
    cpi = pd.read_csv('crisis_prediction_data/fred/fred_inflation.csv')
    cpi.columns = ['date', 'cpi_value']
    cpi['date'] = pd.to_datetime(cpi['date'])
    cpi = cpi.sort_values('date')
    
    # Calculate 12-month percent change (YoY inflation)
    cpi['inflation'] = cpi['cpi_value'].pct_change(periods=12) * 100
    cpi = cpi[['date', 'inflation']].dropna()
    
    print(f"   ✅ Loaded: {len(cpi)} rows")
    print(f"   📅 Range: {cpi['date'].min().strftime('%Y-%m-%d')} to {cpi['date'].max().strftime('%Y-%m-%d')}")
    print()
    
except Exception as e:
    print(f"   ❌ ERROR: {e}")
    exit()

try:
    # 4. INDUSTRIAL PRODUCTION (Monthly)
    print("4️⃣  Loading Industrial Production...")
    indpro = pd.read_csv('crisis_prediction_data/fred/fred_industrial_production.csv')
    indpro.columns = ['date', 'indpro_value']
    indpro['date'] = pd.to_datetime(indpro['date'])
    
    # Calculate 12-month percent change
    indpro['indpro_growth'] = indpro['indpro_value'].pct_change(periods=12) * 100
    indpro = indpro[['date', 'indpro_growth']].dropna()
    
    print(f"   ✅ Loaded: {len(indpro)} rows")
    print(f"   📅 Range: {indpro['date'].min().strftime('%Y-%m-%d')} to {indpro['date'].max().strftime('%Y-%m-%d')}")
    print()
    
except Exception as e:
    print(f"   ❌ ERROR: {e}")
    exit()

try:
    # 5. S&P 500 VOLATILITY (Daily → Monthly)
    print("5️⃣  Loading S&P 500 and calculating Volatility...")
    sp500 = pd.read_csv('crisis_prediction_data/fred/fred_sp500.csv')
    sp500.columns = ['date', 'sp500_value']
    sp500['date'] = pd.to_datetime(sp500['date'])
    
    # Calculate daily returns
    sp500['returns'] = sp500['sp500_value'].pct_change() * 100
    
    # Resample to monthly and calculate rolling volatility
    sp500.set_index('date', inplace=True)
    sp500['volatility'] = sp500['returns'].resample('MS').std()
    sp500 = sp500.reset_index()
    sp500 = sp500[['date', 'volatility']].dropna()
    
    print(f"   ✅ Loaded: {len(sp500)} rows")
    print(f"   📅 Range: {sp500['date'].min().strftime('%Y-%m-%d')} to {sp500['date'].max().strftime('%Y-%m-%d')}")
    print()
    
except Exception as e:
    print(f"   ❌ ERROR: {e}")
    exit()

try:
    # 6. FEDERAL FUNDS RATE (Monthly)
    print("6️⃣  Loading Federal Funds Rate...")
    fedfunds = pd.read_csv('crisis_prediction_data/fred/fred_fed_funds_rate')
    fedfunds.columns = ['date', 'fed_funds_rate']
    fedfunds['date'] = pd.to_datetime(fedfunds['date'])
    
    print(f"   ✅ Loaded: {len(fedfunds)} rows")
    print(f"   📅 Range: {fedfunds['date'].min().strftime('%Y-%m-%d')} to {fedfunds['date'].max().strftime('%Y-%m-%d')}")
    print()
    
except Exception as e:
    print(f"   ❌ ERROR: {e}")
    exit()

try:
    # 7. CREDIT SPREAD (Daily → Monthly)
    print("7️⃣  Loading Credit Spread...")
    credit_spread = pd.read_csv('crisis_prediction_data/fred/fred_credit_spread.csv')
    credit_spread.columns = ['date', 'credit_spread']
    credit_spread['date'] = pd.to_datetime(credit_spread['date'])
    
    # Resample to monthly (take mean)
    credit_spread.set_index('date', inplace=True)
    credit_spread = credit_spread.resample('MS').mean()
    credit_spread = credit_spread.reset_index()
    
    print(f"   ✅ Loaded: {len(credit_spread)} rows")
    print(f"   📅 Range: {credit_spread['date'].min().strftime('%Y-%m-%d')} to {credit_spread['date'].max().strftime('%Y-%m-%d')}")
    print()
    
except Exception as e:
    print(f"   ❌ ERROR: {e}")
    exit()

# ============================================================================
# MERGE ALL DATA ON COMMON DATES
# ============================================================================

print("="*80)
print("🔀 MERGING DATASETS")
print("="*80)
print()

df = master_df.copy()

datasets = [
    (gdp, 'gdp_growth'),
    (unemployment, 'unemployment'),
    (cpi, 'inflation'),
    (indpro, 'indpro_growth'),
    (sp500, 'volatility'),
    (fedfunds, 'fed_funds_rate'),
    (credit_spread, 'credit_spread'),
]

print(f"Starting with {len(df)} dates in target range")
print()

for dataset, col_name in datasets:
    print(f"   Merging {col_name}...")
    
    # Use merge_asof for intelligent date matching
    df = pd.merge_asof(
        df.sort_values('date'),
        dataset.sort_values('date'),
        on='date',
        direction='nearest'
    )
    
    non_null = df[col_name].notna().sum()
    print(f"      ✅ {non_null} values matched")

print()

# ============================================================================
# LOAD CRISIS LABELS
# ============================================================================

print("="*80)
print("🚨 LOADING CRISIS LABELS")
print("="*80)
print()

try:
    print("Attempting to load Kaggle crisis labels...")
    crisis_labels = pd.read_csv('crisis_prediction_data/kaggle_crisis_labels/kaggle_financial_crisis.csv')
    
    if 'crisis' in crisis_labels.columns:
        crisis_labels = crisis_labels[['date', 'crisis']]
        crisis_labels['date'] = pd.to_datetime(crisis_labels['date'])
        
        df = pd.merge(df, crisis_labels, on='date', how='left')
        crisis_count = df['crisis'].sum()
        print(f"✅ Loaded {int(crisis_count)} labeled crisis events")
    else:
        print("⚠️  'crisis' column not found in Kaggle data")
        print("Creating manual crisis labels...")
        df['crisis'] = 0
        
except Exception as e:
    print(f"⚠️  Could not load Kaggle data: {e}")
    print("Creating manual crisis labels based on known dates...")
    df['crisis'] = 0
    
    # Known US crisis periods
    crisis_periods = [
        ('2000-03-01', '2002-10-01'),   # Dot-com bubble
        ('2007-12-01', '2009-06-01'),   # 2008 Financial Crisis
        ('2020-02-01', '2020-05-01'),   # COVID-19
    ]
    
    for start, end in crisis_periods:
        mask = (df['date'] >= start) & (df['date'] <= end)
        df.loc[mask, 'crisis'] = 1
    
    print(f"✅ Created {df['crisis'].sum()} labeled crisis periods")

print()

# ============================================================================
# CALCULATE ADDITIONAL FEATURES
# ============================================================================

print("="*80)
print("🧮 CALCULATING ADDITIONAL FEATURES")
print("="*80)
print()

if 'credit_growth' not in df.columns:
    df['credit_growth'] = df['indpro_growth'].fillna(0)
    print("✅ Created credit_growth (from industrial production)")
else:
    df['credit_growth'] = df['credit_growth'].fillna(0)

if 'npl_ratio' not in df.columns:
    if 'credit_spread' in df.columns and df['credit_spread'].notna().any():
        min_spread = df['credit_spread'].min()
        max_spread = df['credit_spread'].max()
        df['npl_ratio'] = (df['credit_spread'] - min_spread) / (max_spread - min_spread) * 15
    else:
        df['npl_ratio'] = 3.0
    print("✅ Created npl_ratio (from credit spread)")
else:
    df['npl_ratio'] = df['npl_ratio'].fillna(3.0)

if 'debt_gdp' not in df.columns:
    if 'fed_funds_rate' in df.columns and df['fed_funds_rate'].notna().any():
        rate_min = df['fed_funds_rate'].min()
        rate_max = df['fed_funds_rate'].max()
        df['debt_gdp'] = (df['fed_funds_rate'] - rate_min) / (rate_max - rate_min) * 120
    else:
        df['debt_gdp'] = 60.0
    print("✅ Created debt_gdp (from fed funds rate)")
else:
    df['debt_gdp'] = df['debt_gdp'].fillna(60.0)

print()

# ============================================================================
# HANDLE MISSING VALUES
# ============================================================================

print("="*80)
print("🧹 HANDLING MISSING VALUES")
print("="*80)
print()

print(f"Before cleaning:")
missing_before = df.isnull().sum()
for col in df.columns:
    if missing_before[col] > 0:
        pct = (missing_before[col] / len(df)) * 100
        print(f"   {col}: {missing_before[col]} ({pct:.1f}%)")

print()

# Drop rows where date is missing
df = df.dropna(subset=['date'])

# Limited forward/backward fill
numeric_cols = df.select_dtypes(include=[np.number]).columns
for col in numeric_cols:
    df[col] = df[col].fillna(method='ffill', limit=3)
    df[col] = df[col].fillna(method='bfill', limit=3)

# Drop remaining NaN
df = df.dropna()

print(f"After cleaning:")
print(f"   Remaining rows: {len(df)}")
print(f"   Missing data: {df.isnull().sum().sum()} cells")
print()

# ============================================================================
# FINAL PREPARATION
# ============================================================================

print("="*80)
print("✨ FINAL DATASET PREPARATION")
print("="*80)
print()

required_columns = [
    'date',
    'gdp_growth',
    'inflation',
    'unemployment',
    'credit_growth',
    'volatility',
    'npl_ratio',
    'debt_gdp',
    'crisis'
]

if 'volatility' in df.columns:
    df = df.rename(columns={'volatility': 'stock_volatility'})
    required_columns[5] = 'stock_volatility'

df_final = df[required_columns].copy()
df_final = df_final.sort_values('date').reset_index(drop=True)

print(f"📊 Final dataset shape: {df_final.shape}")
print(f"📅 Date range: {df_final['date'].min().strftime('%Y-%m-%d')} to {df_final['date'].max().strftime('%Y-%m-%d')}")
print(f"🚨 Number of crisis events: {df_final['crisis'].sum()}")
print(f"📈 Crisis ratio: {(df_final['crisis'].sum() / len(df_final)) * 100:.2f}%")
print()

# Validation checks
if len(df_final) < 240:
    print(f"⚠️  WARNING: Only {len(df_final)} rows (need 240+ for good model)")
if df_final['crisis'].sum() < 5:
    print(f"⚠️  WARNING: Only {df_final['crisis'].sum()} crisis events (need 5+)")
if df_final.isnull().sum().sum() > 0:
    print(f"⚠️  WARNING: Still has {df_final.isnull().sum().sum()} missing values")

print()

# ============================================================================
# SAVE FINAL DATASET
# ============================================================================

# Create output folder if not exists
os.makedirs('crisis_prediction_data/merged_data', exist_ok=True)

output_file = 'crisis_prediction_data/merged_data/crisis_prediction_training_data_FIXED.csv'
df_final.to_csv(output_file, index=False)

print("="*80)
print("✅ SUCCESS!")
print("="*80)
print()
print(f"📁 Dataset saved: {output_file}")
print()
print("📋 Summary Statistics:")
print(df_final.describe())
print()
print("📝 First 10 rows:")
print(df_final.head(10))
print()
print("="*80)
print("🎯 NEXT STEP: Run the Crisis Prediction Model")
print("="*80)
print()
print("Command:")
print(f"python crisis_prediction_with_csv.py --data {output_file}")
print()
