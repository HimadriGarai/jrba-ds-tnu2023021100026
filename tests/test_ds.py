
import pytest

from stats_utils import (
    pct_change,
    sample_std,
    proportion_ci,
    two_sided_p,
    bonferroni,
    mape,
)


# 1. Percentage change
def test_pct_change_increase():
    assert pct_change(200, 250) == 25.0


def test_pct_change_decrease():
    assert pct_change(250, 200) == -20.0


# 2. Sample standard deviation
def test_sample_std():
    assert sample_std([2, 4, 4, 4, 5, 5, 7, 9]) == 2.138


# 3. Proportion confidence interval
def test_proportion_ci():
    low, high = proportion_ci(48, 1200)
    assert low == 0.0289
    assert high == 0.0511


# 4. Two-sided p-value
def test_two_sided_p_positive():
    assert two_sided_p(1.96) == 0.05


def test_two_sided_p_negative():
    assert two_sided_p(-2.896) == 0.0038


def test_two_sided_p_zero():
    assert two_sided_p(0) == 1.0


# 5. Bonferroni correction
def test_bonferroni_multiple_values():
    assert bonferroni([0.0001, 0.1343, 0.0384]) == [
        0.0003, 0.4029, 0.1152
    ]


def test_bonferroni_caps_at_one():
    assert bonferroni([0.02, 0.5]) == [0.04, 1.0]


# 6. MAPE
def test_mape_skips_zero_actual():
    assert mape([100, 0, 200], [90, 5, 230]) == 12.5
