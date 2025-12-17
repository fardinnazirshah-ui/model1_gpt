# SCRIPT 1: DOWNLOAD FRED DATA
# File: download_fred_data.py
# Purpose: Download economic indicators from Federal Reserve FRED API
# Time: 5 minutes
# Output: Creates CSV files in crisis_prediction_data/fred/

import pandas as pd
from fredapi import Fred
import os
import sys

print("="*80)
print("📊 FRED DATA DOWNLOADER")
print("="*80)
print()

# Step 1: Check if fredapi is installed
try:
    from fredapi import Fred
    print("✅ fredapi library found")
except ImportError:
    print("❌ fredapi not installed")
    print()
    print("Installing fredapi...")
    os.system('pip install fredapi')
    print("✅ fredapi installed")
    from fredapi import Fred

print()

# Step 2: Get API key from user
print("📝 FRED API KEY SETUP")
print("-" * 80)
print()
print("To get your FREE API key:")
print("  1. Go to: https://fred.stlouisfed.org/docs/api/api_key.html")
print("  2. Click 'Request API Key'")
print("  3. Fill out the form")
print("  4. Check your email for the key")
print()

API_KEY = input("Paste your FRED API key here: ").strip()

if not API_KEY or len(API_KEY) < 20:
    print("❌ Invalid API key (too short)")
    print("Please get a valid key from: https://fred.stlouisfed.org/docs/api/api_key.html")
    sys.exit(1)

print()

# Step 3: Initialize FRED connection
print("🔗 Connecting to FRED...")
try:
    fred = Fred(api_key=API_KEY)
    print("✅ Connected to FRED successfully")
except Exception as e:
    print(f"❌ Error connecting to FRED: {e}")
    print("Check your API key and try again")
    sys.exit(1)

print()

# Step 4: Create output folder
output_folder = 'crisis_prediction_data/fred'
os.makedirs(output_folder, exist_ok=True)
print(f"📁 Output folder: {output_folder}")

print()

# Step 5: Dictionary of series to download
# Format: 'filename': 'FRED_SERIES_ID'
series_to_download = {
    'gdp_growth': 'GDPC1',                    # Real GDP
    'unemployment': 'UNRATE',                  # Unemployment Rate
    'inflation': 'CPIAUCSL',                   # Consumer Price Index (inflation)
    'industrial_production': 'INDPRO',         # Industrial Production
    'stock_volatility': 'VIXCLS',              # VIX - Volatility Index
    'fed_funds_rate': 'FEDFUNDS',              # Federal Funds Rate
    'treasury_10y': 'DGS10',                   # 10-Year Treasury Rate
    'credit_spreads': 'BAMLH0A0HYM2',          # High Yield Spread (Credit Risk)
    'nonfarm_payroll': 'PAYEMS',               # Nonfarm Employment
}

print("="*80)
print("📥 DOWNLOADING FRED DATA")
print("="*80)
print()

# Step 6: Download each series
successful_downloads = 0
failed_downloads = 0

for filename, series_id in series_to_download.items():
    try:
        print(f"Downloading {filename} ({series_id})...", end=" ")
        
        # Get data from FRED
        data = fred.get_series(series_id)
        
        # Convert to DataFrame with proper format
        df = pd.DataFrame({
            'date': data.index,
            filename: data.values
        })
        
        # Save as CSV
        output_file = os.path.join(output_folder, f'fred_{filename}.csv')
        df.to_csv(output_file, index=False)
        
        print(f"✅ ({len(df)} records)")
        successful_downloads += 1
        
    except Exception as e:
        print(f"❌ Error: {str(e)[:50]}")
        failed_downloads += 1

print()
print("="*80)
print("📊 DOWNLOAD SUMMARY")
print("="*80)
print(f"Successful: {successful_downloads}")
print(f"Failed: {failed_downloads}")
print()

# Step 7: Verify files
print("📋 Verifying downloaded files...")
print()
files_created = []
for filename in series_to_download.keys():
    filepath = os.path.join(output_folder, f'fred_{filename}.csv')
    if os.path.exists(filepath):
        file_size = os.path.getsize(filepath)
        files_created.append(filename)
        print(f"  ✅ fred_{filename}.csv ({file_size:,} bytes)")
    else:
        print(f"  ❌ fred_{filename}.csv (not found)")

print()

if successful_downloads == len(series_to_download):
    print("="*80)
    print("✅ ALL FILES DOWNLOADED SUCCESSFULLY!")
    print("="*80)
    print()
    print("📁 Files location:")
    print(f"   {os.path.abspath(output_folder)}")
    print()
    print("📝 Next steps:")
    print("   1. Run: python audit_data_ranges.py")
    print("   2. Run: python merge_datasets_fixed.py")
    print("   3. Run: python crisis_prediction_with_csv.py")
    print()
else:
    print("⚠️  Some downloads failed. Check your API key and internet connection.")
    print("   You can re-run this script to retry failed downloads.")

print()
