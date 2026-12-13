# Task 4 – Bug Fix Report

## Bug 1: Incorrect Percentage Change

- **File:** `stats_utils.py`
- **Problem:** The percentage change calculation used the new value as the denominator instead of the old value.
- **Fix:** Changed the formula to `(new - old) / old * 100`.
- **Validation:** Tested both increase and decrease cases.
- **Tests:** `test_pct_change_increase`, `test_pct_change_decrease`
- **Commit:** `cb1bbf3` – Fix: correct percentage change calculation
- **How I found it:** Reviewed the percentage change formula and checked it against known numerical examples.

## Bug 2: Incorrect Sample Standard Deviation

- **File:** `stats_utils.py`
- **Problem:** The calculation divided by the number of observations instead of using the sample standard deviation denominator, n - 1.
- **Fix:** Changed the denominator to `len(values) - 1`.
- **Validation:** Checked the result against the expected sample standard deviation.
- **Test:** `test_sample_std`
- **Commit:** `2f5caaa` – Fix: correct sample standard deviation calculation
- **How I found it:** Compared the implementation with the sample standard deviation formula.

## Bug 3: Incorrect Proportion Confidence Interval

- **File:** `stats_utils.py`
- **Problem:** The standard error formula divided by n outside the square root instead of inside it.
- **Fix:** Corrected the standard error to `sqrt(p * (1 - p) / n)`.
- **Validation:** Checked the confidence interval against the expected lower and upper bounds.
- **Test:** `test_proportion_ci`
- **Commit:** `647da3e` – Fix: correct proportion confidence interval calculation
- **How I found it:** Reviewed the confidence interval formula and validated it with a known example.

## Bug 4: Incorrect Two-Sided P-Value

- **File:** `stats_utils.py`
- **Problem:** The two-sided p-value calculation did not correctly handle the absolute value of the z-score and the two tails.
- **Fix:** Used `2 * (1 - NormalDist().cdf(abs(z)))` and rounded the result to four decimal places.
- **Validation:** Checked positive, negative, and zero z-scores.
- **Tests:** `test_two_sided_p_positive`, `test_two_sided_p_negative`, `test_two_sided_p_zero`
- **Commit:** `87e3740` – Fix: correct two-sided p-value calculation
- **How I found it:** Compared the function's output with expected p-values for known z-scores.

## Bug 5: Incorrect Bonferroni Adjustment

- **File:** `stats_utils.py`
- **Problem:** The adjusted p-values were not correctly capped at 1.
- **Fix:** Multiplied each p-value by the number of comparisons and capped the result at 1.
- **Validation:** Tested multiple p-values and the upper limit.
- **Tests:** `test_bonferroni_multiple_values`, `test_bonferroni_caps_at_one`
- **Commit:** `8d58264` – Fix: correct Bonferroni adjustment calculation
- **How I found it:** Checked the adjustment formula and tested cases where the adjusted value exceeded 1.

## Bug 6: MAPE Division by Zero

- **File:** `stats_utils.py`
- **Problem:** Actual values equal to zero caused division by zero during MAPE calculation.
- **Fix:** Excluded zero actual values from the percentage error calculation.
- **Validation:** Tested a dataset containing a zero actual value.
- **Test:** `test_mape_skips_zero_actual`
- **Commit:** `5274b79` – Fix: skip zero actuals in MAPE calculation
- **How I found it:** Reviewed the MAPE formula and tested an input containing a zero actual value.

## Final Validation

- All six bug fixes have been implemented.
- 19 automated tests are passing locally.
- Full test command: `python -m pytest -v`
- Latest local result: **19 passed**.