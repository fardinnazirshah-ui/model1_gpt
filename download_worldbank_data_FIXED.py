# WORLD BANK DATA DOWNLOADER - FIXED VERSION
# File: download_worldbank_data_FIXED.py
# This version handles common errors and has fallback methods
# Time: 5-10 minutes
# Output: CSV files in crisis_prediction_data/world_bank/

import os
import sys
import pandas as pd
import warnings
warnings.filterwarnings('ignore')

print("="*80)
print("🌍 WORLD BANK DATA DOWNLOADER - FIXED VERSION")
print("="*80)
print()

# ============================================================================
# STEP 1: CREATE OUTPUT FOLDER
# ============================================================================

output_folder = 'crisis_prediction_data/world_bank'
os.makedirs(output_folder, exist_ok=True)
print(f"✓ Output folder: {output_folder}")
print()

# ============================================================================
# STEP 2: TRY TO IMPORT REQUIRED LIBRARIES
# ============================================================================

print("Checking libraries...")

try:
    import wbdata
    print("✓ wbdata found")
    use_wbdata = True
except ImportError:
    print("⚠ wbdata not found - will use alternative method")
    use_wbdata = False

try:
    import requests
    print("✓ requests found")
    use_requests = True
except ImportError:
    print("⚠ requests not found - installing...")
    os.system('pip install requests')
    import requests
    use_requests = True

print()

# ============================================================================
# METHOD 1: USING DIRECT API CALLS (Most Reliable)
# ============================================================================

print("="*80)
print("DOWNLOADING WORLD BANK DATA - METHOD 1: Direct API")
print("="*80)
print()

# World Bank API endpoint
BASE_URL = "https://api.worldbank.org/v2"

# Indicators to download
# Format: 'filename': ('indicator_code', 'display_name')
indicators = {
    'gdp_growth': ('NY.GDP.MKTP.KD.ZG', 'GDP growth (annual %)'),
    'inflation': ('FP.CPI.TOTL.ZG', 'Inflation (annual %)'),
    'unemployment': ('SL.UEM.TOTL.ZS', 'Unemployment (% of labor force)'),
    'fdi_inflows': ('BX.KLT.DINV.CD.WD.GD.ZS', 'FDI inflows (% of GDP)'),
    'debt_gdp': ('GC.DOD.TOTL.GD.ZS', 'Central govt debt (% of GDP)'),
    'trade_gdp': ('NE.TRD.GNRL.ZS', 'Trade (% of GDP)'),
    'stock_market_cap': ('CM.MKT.LCAP.GD.ZS', 'Market cap (% of GDP)'),
    'interest_rate_real': ('FR.INR.RINR', 'Real interest rate (%)'),
}

# Country code
print("Enter country code (default: US)")
print("Examples: US, GB, DE, FR, JP, CN, IN, BR, etc.")
print()
country = input("Country code [US]: ").strip().upper() or "US"
print()

successful = 0
failed = 0

for filename, (indicator_code, display_name) in indicators.items():
    try:
        print(f"Downloading {display_name}...", end=" ")
        sys.stdout.flush()
        
        # Build API URL
        url = f"{BASE_URL}/country/{country}/indicator/{indicator_code}?format=json&per_page=100"
        
        # Make request with timeout
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        
        # Parse JSON
        data = response.json()
        
        # Check if data exists
        if len(data) < 2 or data[1] is None:
            print("❌ (No data available)")
            failed += 1
            continue
        
        # Extract records
        records = data[1]
        rows = []
        
        for record in records:
            if record and record.get('value') is not None:
                try:
                    year = int(record.get('date', ''))
                    value = float(record['value'])
                    
                    # Only include years 2000-2024
                    if 2000 <= year <= 2024:
                        rows.append({
                            'year': year,
                            filename: value
                        })
                except (ValueError, TypeError):
                    continue
        
        # Sort by year
        rows.sort(key=lambda x: x['year'])
        
        if not rows:
            print("❌ (No valid data)")
            failed += 1
            continue
        
        # Create DataFrame
        df = pd.DataFrame(rows)
        
        # Save to CSV
        output_file = os.path.join(output_folder, f'wb_{filename}.csv')
        df.to_csv(output_file, index=False)
        
        print(f"✅ ({len(df)} records, {df['year'].min():.0f}-{df['year'].max():.0f})")
        successful += 1
        
    except requests.exceptions.Timeout:
        print("❌ (Timeout - server too slow)")
        failed += 1
    except requests.exceptions.ConnectionError:
        print("❌ (Connection error - check internet)")
        failed += 1
    except Exception as e:
        print(f"❌ ({str(e)[:40]}...)")
        failed += 1

print()
print("="*80)
print("DOWNLOAD RESULTS")
print("="*80)
print(f"Successful: {successful}/8")
print(f"Failed: {failed}/8")
print()

# ============================================================================
# STEP 3: VERIFY FILES
# ============================================================================

print("="*80)
print("VERIFYING FILES")
print("="*80)
print()

all_files = []
for filename in indicators.keys():
    filepath = os.path.join(output_folder, f'wb_{filename}.csv')
    if os.path.exists(filepath):
        file_size = os.path.getsize(filepath)
        print(f"✅ wb_{filename}.csv ({file_size:,} bytes)")
        all_files.append(filename)
    else:
        print(f"❌ wb_{filename}.csv (NOT FOUND)")

print()

# ============================================================================
# STEP 4: IF DOWNLOADS FAILED, PROVIDE MANUAL FALLBACK
# ============================================================================

if successful < 4:
    print("="*80)
    print("⚠️  DOWNLOADS INCOMPLETE - MANUAL FALLBACK")
    print("="*80)
    print()
    print("If automatic download failed, do this manually:")
    print()
    print("1. Go to: https://data.worldbank.org")
    print()
    print("2. For each indicator below:")
    print("   a. Click 'Indicators' at top")
    print("   b. Search for indicator name")
    print("   c. Click on indicator")
    print("   d. Click 'Download' → CSV")
    print("   e. Save with filename below")
    print("   f. Move to: crisis_prediction_data/world_bank/")
    print()
    print("INDICATORS TO DOWNLOAD:")
    print()
    for filename, (code, display_name) in indicators.items():
        print(f"   Indicator: {display_name}")
        print(f"   Save as: wb_{filename}.csv")
        print()
    print()
    print("3. Once all 8 files are downloaded, run:")
    print("   python audit_data_ranges.py")
    print()

# ============================================================================
# STEP 5: SUMMARY
# ============================================================================

print("="*80)
print("✅ DOWNLOAD COMPLETE")
print("="*80)
print()
print(f"Files location: {os.path.abspath(output_folder)}")
print(f"Files created: {len(all_files)}/8")
print()

if len(all_files) >= 4:
    print("✓ Sufficient data downloaded - Ready to proceed!")
    print()
    print("Next steps:")
    print("  1. python audit_data_ranges.py")
    print("  2. python merge_datasets_fixed.py")
    print("  3. python crisis_prediction_with_csv.py")
    print()
elif len(all_files) > 0:
    print("⚠️  Partial download - Some files are missing")
    print()
    print("To complete:")
    print("  1. Manually download missing files from https://data.worldbank.org")
    print("  2. Place in: crisis_prediction_data/world_bank/")
    print("  3. Then run: python audit_data_ranges.py")
    print()
else:
    print("❌ No files downloaded")
    print()
    print("Try alternative method:")
    print("  1. Go to: https://data.worldbank.org")
    print("  2. Manually download each indicator as CSV")
    print("  3. Save to: crisis_prediction_data/world_bank/")
    print("  4. Use filenames: wb_gdp_growth.csv, wb_inflation.csv, etc.")
    print()

print()
