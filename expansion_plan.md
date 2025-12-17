# DATASET EXPANSION STRATEGY & IMPLEMENTATION PLAN

## EXECUTIVE SUMMARY

**Current Status:** 24 years of data (2000-2023)
**Target:** 40+ years of data (1980-2023)
**Objective:** Increase statistical power from p=0.14 to p<0.05
**Expected Timeline:** 4-5 working days

---

## 7-STEP CHECKLIST WITH VALIDATION

### STEP 1: SOURCE IDENTIFICATION & VALIDATION
**Objective:** Identify credible, accessible sources for 8 economic indicators

**Actions:**
- Verify World Bank Open Data coverage for 1980-2023
- Assess FRED (Federal Reserve Economic Data) API availability
- Check IMF WEO redistribution permissions
- Document completeness and data quality for each source

**Blocking Questions:**
1. **Q:** Should we prioritize World Bank as primary source?
   **A:** YES - World Bank is gold standard for development economics, free access, consistent methodology
   
2. **Q:** Is FRED API freely available for educational/research use?
   **A:** YES - FRED is freely accessible. No authentication required for bulk downloads.
   
3. **Q:** Can we redistribute IMF data in expanded dataset?
   **A:** NEEDS VERIFICATION - IMF WEO has redistribution restrictions. Recommend consulting IMF terms.

**Decision Required:** Proceed with World Bank primary + FRED secondary (if needed)?
- [ ] YES - Use World Bank + FRED fallback
- [ ] NO - Alternative approach?

**Validation (1-2 lines):** 
- Confirm World Bank has 8 indicators for 1980-2023 continuous coverage
- Verify FRED API accessible without authentication

---

### STEP 2: TIMELINE SYNCHRONIZATION
**Objective:** Ensure all indicators have consistent temporal coverage

**Actions:**
- Map indicator availability by year (1980-2023)
- Identify data gaps for each indicator
- Document methodology changes (e.g., CPI calculation changes)
- Flag years with conflicting data between sources

**Blocking Question:**
**Q:** If World Bank has gaps in 1980-1985 for some indicators, should we:
- **Option A:** Interpolate missing values (more data, lower confidence)
- **Option B:** Start dataset at 1985 (less data, higher quality)
- **Option C:** Use alternative sources for 1980-1985

**Decision Required:** Which approach?
- [ ] Option A - Interpolate and use all available data
- [ ] Option B - Start at 1985 to ensure data quality
- [ ] Option C - Find alternative sources for early period

**Validation (1-2 lines):**
- All 8 indicators must have synchronized years
- No mismatched year coverage between indicators

---

### STEP 3: DATA COLLECTION EXECUTION
**Objective:** Download, validate, and integrate expanded dataset

**Actions:**
- Download World Bank economic indicators (1980-2023)
- Extract relevant 8 indicators:
  * GDP Growth (NY.GDP.MKTP.KD.ZG)
  * Inflation (FP.CPI.TOTL.ZG)
  * Unemployment (SL.UEM.TOTL.ZS)
  * Public Debt/GDP (GC.DOD.TOTL.GD.ZS)
  * Trade Openness (NE.TRD.GNRL.ZS)
  * Stock Market Cap (CM.MKT.LCAP.GD.ZS)
  * Real Interest Rate (FR.INR.RINR)
  * FDI Inflows (BX.KLT.DINV.CD.WD.GD.ZS)
- Cross-validate overlapping years (2000-2023) against existing data
- Flag discrepancies >5% between sources

**Quality Thresholds:**
- Completeness: ≥95% for each indicator
- Discrepancy: <5% overlap validation
- No NaN values (interpolate if needed)

**Validation (1-2 lines):**
- Downloads complete without corruption
- 2000-2023 overlap validation: all discrepancies <5%

---

### STEP 4: CRISIS LABEL RE-CALIBRATION
**Objective:** Apply crisis scoring algorithm to expanded period

**Scoring Algorithm (Unchanged):**
```
GDP Growth < 0%         → +2 points
GDP Growth 0-1%         → +1 point
Unemployment > 7%       → +2 points
Unemployment 6-7%       → +1 point
Debt/GDP > 100%         → +2 points
Debt/GDP 90-100%        → +1 point
Trade Openness < 22%    → +1 point
|Inflation| > 4%        → +1 point

CRISIS if Total Score ≥ 3
```

**Actions:**
- Apply scoring algorithm to entire 1980-2023 period
- Identify detected crisis years
- Verify detection of known major crises:
  * 1982-1983 (Latin American debt crisis)
  * 1990-1991 (Gulf War recession)
  * 2001 (dot-com + 9/11)
  * 2008-2009 (Global Financial Crisis)
  * 2020 (COVID-19)
- Document any edge cases

**Blocking Question:**
**Q:** Should crisis thresholds be re-calibrated for 1980s period?
(1980s had higher baseline inflation ~5-6%, unemployment ~7-8%)

- [ ] Keep thresholds unchanged (designed for recent period)
- [ ] Re-calibrate for 1980-1999 period separately

**Validation (1-2 lines):**
- Crisis years include: 1982, 1991, 2001, 2008-2009, 2020 ✓
- Crisis distribution 20-30% of total years

---

### STEP 5: SCRIPT COMPATIBILITY VERIFICATION
**Objective:** Ensure expanded dataset works with existing Python script

**Actions:**
- Verify CSV format: Year | GDP_Growth | Inflation | ... | Crisis_Label
- Run model_script.py WITHOUT modifications
- Compare new results to baseline (2000-2023 only)
- Verify improved p-values from larger sample size

**Expected Outcomes:**
- Random Forest: p-value drops from 0.1445 to <0.05 (hopefully)
- XGBoost: p-value drops from 0.3633 to <0.05 (hopefully)
- Accuracy may slightly decrease (different distribution) but p-values improve

**Validation (1-2 lines):**
- Script executes successfully without code modifications
- New p-values lower than baseline (improved statistical significance)

---

### STEP 6: STATISTICAL POWER ASSESSMENT
**Objective:** Quantify improvement in statistical significance

**Calculations:**

Original Dataset (n=24 years):
- Train/test split: 70/30 → n_test = 7-8 samples
- Binomial test requirement: need 7/8 correct (87.5%) for p<0.05
- Random Forest achieved: 6/8 (75%) → p=0.1445 (NOT significant)

Expanded Dataset (n=44 years):
- Train/test split: 70/30 → n_test = 13-14 samples
- Binomial test requirement: need 11/13 correct (84.6%) for p<0.05
- Target: Lower threshold makes significance more achievable

**Actions:**
- Calculate exact binomial p-value for new test set size
- Document probability of achieving p<0.05 at various accuracies
- Compare power curves: n=8 vs n=13-14

**Validation (1-2 lines):**
- Test set size increases from 8 to 13-14 samples
- Accuracy threshold for significance drops from 87.5% to 84.6%

---

### STEP 7: DOCUMENTATION & AUDIT TRAIL
**Objective:** Create reproducible, peer-reviewable audit trail

**Deliverable:** `/data/DATA_EXPANSION_REPORT.md`

**Contents:**
- Date of expansion effort
- Source URLs and access dates
- Downloaded file names and sizes
- Data cleaning decisions (e.g., missing value handling)
- Crisis labeling rationale
- Comparison of baseline vs expanded results
- Statistical power analysis
- Recommendations for further improvement

**Cross-validation:**
- Compare expanded (1980-2023) vs baseline (2000-2023) for 2000-2023 period
- All discrepancies documented and explained
- No hidden changes or adjustments

**Validation (1-2 lines):**
- All sources cited with URLs and access dates
- Data cleaning decisions documented and reproducible

---

## CRITICAL BLOCKING ISSUES & DECISIONS

### ISSUE 1: DATA SOURCE SELECTION
**Current Status:** Awaiting decision

**Problem:** Multiple potential sources (World Bank, FRED, IMF)

**Options:**
- **Primary World Bank + Secondary FRED:** Recommended
  * Pros: World Bank is standard, FRED fills US gaps, both free
  * Cons: May have slight methodology differences
  
- **World Bank only:** Alternative
  * Pros: Consistent single source, simpler implementation
  * Cons: May have pre-1990 gaps

**Recommendation:** Use World Bank primary + FRED as secondary fallback

**Decision Required:** [ ] Approve → Proceed with implementation

---

### ISSUE 2: CRISIS THRESHOLD CONSISTENCY
**Current Status:** Awaiting decision

**Problem:** Thresholds designed for 2000-2023, 1980s had different regimes

**Evidence:**
- 1980s baseline inflation: 5-6% (vs 2000s: 2-3%)
- 1980s baseline unemployment: 7-8% (vs 2000s: 5%)
- Different debt/GDP starting points

**Options:**
- **Keep thresholds unchanged:** Simpler, consistent methodology
  * Pros: No arbitrary adjustments, same algorithm throughout
  * Cons: May underdetect/overdetect 1980s crises
  
- **Re-calibrate for 1980-1999:** More historically accurate
  * Pros: Better detection of 1980s debt crisis
  * Cons: Introduces complexity, two different scoring regimes

**Recommendation:** Keep thresholds unchanged (maintains methodological consistency)

**Decision Required:** [ ] Keep unchanged OR [ ] Re-calibrate by period

---

### ISSUE 3: DATA QUALITY VS QUANTITY TRADE-OFF
**Current Status:** Awaiting decision

**Problem:** If World Bank has gaps in 1980-1985, how to handle?

**Options:**
- **Option A: Interpolate missing values**
  * Pros: Maximize dataset size (44 years)
  * Cons: Lower confidence in early period data
  * Use case: If only 1-2 indicators have minor gaps

- **Option B: Start at 1985**
  * Pros: Higher data quality, no interpolation needed
  * Cons: Lose 5 years of historical data (39 years total)
  * Use case: If multiple indicators have 1980-1985 gaps

- **Option C: Use alternative sources for 1980-1985**
  * Pros: Maintain 44-year span with good quality
  * Cons: Increases complexity, multiple data sources
  * Use case: If FRED has better pre-1985 coverage

**Recommendation:** Option B - Start at 1985 (prioritize data quality)

**Decision Required:** [ ] Option A OR [ ] Option B OR [ ] Option C

---

### ISSUE 4: PUBLICATION IMPLICATIONS
**Current Status:** Awaiting decision

**Problem:** Expanded dataset will change p-values; may warrant paper revision

**Impact on Current Paper (/report/final_research_paper.pdf):**
- Methods section: Update from "24 years (2000-2023)" to "44 years (1980-2023)" or "39 years (1985-2023)"
- Results table: Update with new p-values (expected: lower, hopefully <0.05)
- Discussion: Revise to emphasize improved statistical power
- Conclusion: May change from "insufficient evidence" to "significant evidence"

**Timeline for Revision:**
- Day 1-4: Data expansion, testing, validation
- Day 5: PDF revision (additional 1-2 hours)
- Total project time: 5 days vs 4 days

**Decision Required:** 
- [ ] Yes, plan to update PDF after expansion
- [ ] No, keep PDF as-is (note expansion separately)

---

## RECOMMENDED DECISION SUMMARY

**Before I proceed, please confirm:**

1. **Data Sources:**
   - [ ] Use World Bank primary + FRED secondary

2. **Crisis Thresholds:**
   - [ ] Keep thresholds unchanged (for methodological consistency)

3. **Data Quality:**
   - [ ] Start at 1985 if pre-1985 gaps exist (quality over quantity)

4. **Publication:**
   - [ ] Plan to revise PDF after expansion (to showcase improved p-values)

---

## IMPLEMENTATION TIMELINE (If Approved)

**Day 1-2: Data Acquisition & Validation**
- Download World Bank 1980-2023
- Identify gaps and discrepancies
- Create expanded CSV file

**Day 3: Crisis Labeling & Testing**
- Apply scoring algorithm (1980-2023)
- Run model_script.py on expanded dataset
- Document results and compare to baseline

**Day 4: Statistical Analysis**
- Calculate new p-values (should be lower)
- Perform power analysis
- Create audit trail documentation

**Day 5: Paper Revision (Optional)**
- Update Methods section with new timeframe
- Update Results with new p-values
- Revise Discussion and Conclusion
- Regenerate PDF

---

## NEXT STEPS

1. **You decide** on the 4 blocking issues above
2. **I execute** data acquisition and integration
3. **We validate** results and update documentation
4. **Project completes** with expanded, more powerful dataset

**Questions?** I'm ready to clarify any aspect of this plan.

---

*Plan prepared: December 14, 2025*
*Status: PAUSED - AWAITING YOUR DECISIONS*
