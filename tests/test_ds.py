
import pytest
import pandas as pd

from analysis import load_raw, clean_orders, kpis
from abtest import sample_size_per_group, srm_check, proportion_test
from forecast import time_split, mae, mape as forecast_mape
from stats_utils import (
    pct_change,
    sample_std,
    proportion_ci,
    two_sided_p,
    bonferroni,
    mape,
)


# =========================
# STATS_UTILS TESTS (10)
# =========================

def test_pct_change_increase():
    assert pct_change(200, 250) == 25.0


def test_pct_change_decrease():
    assert pct_change(250, 200) == -20.0


def test_sample_std():
    assert sample_std([2, 4, 4, 4, 5, 5, 7, 9]) == 2.138


def test_proportion_ci():
    low, high = proportion_ci(48, 1200)
    assert low == 0.0289
    assert high == 0.0511


def test_two_sided_p_positive():
    assert two_sided_p(1.96) == 0.05


def test_two_sided_p_negative():
    assert two_sided_p(-2.896) == 0.0038


def test_two_sided_p_zero():
    assert two_sided_p(0) == 1.0


def test_bonferroni_multiple_values():
    assert bonferroni([0.0001, 0.1343, 0.0384]) == [
        0.0003, 0.4029, 0.1152
    ]


def test_bonferroni_caps_at_one():
    assert bonferroni([0.02, 0.5]) == [0.04, 1.0]


def test_mape_skips_zero_actual():
    assert mape([100, 0, 200], [90, 5, 230]) == 12.5


# =========================
# ANALYSIS TESTS (3)
# =========================

def test_load_raw_with_tmp_path(tmp_path):
    csv_file = tmp_path / "sample.csv"
    csv_file.write_text(
        "order_id,customer_id\n1,C1\n",
        encoding="utf-8"
    )

    df = load_raw(csv_file)

    assert len(df) == 1
    assert df.iloc[0]["customer_id"] == "C1"


def test_load_raw_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_raw(tmp_path / "missing.csv")


def test_clean_orders_and_revenue():
    raw = pd.DataFrame({
        "order_id": ["1", "1", "2"],
        "customer_id": ["C1", "C1", "C2"],
        "category": [" cotton ", "cotton", "silk"],
        "payment": [" cash ", "cash", "upi"],
        "unit_price": ["Rs 100", "Rs 100", "Rs 200"],
        "order_date": ["2026-01-01", "2026-01-01", "02-01-2026"],
        "delivered_late": ["No", "No", "Yes"],
        "returned": ["No", "No", "Yes"],
        "quantity": ["2", "2", "3"],
        "courier": ["A", "A", "B"],
        "zone": ["Tamil Nadu", "Tamil Nadu", "Other South"]
    })

    clean = clean_orders(raw)

    assert len(clean) == 2
    assert clean["revenue"].tolist() == [200, 600]
    assert clean["category"].tolist() == ["Cotton", "Silk"]
    assert clean["payment"].tolist() == ["CASH", "UPI"]


# =========================
# A/B TESTING TESTS (3)
# =========================

def test_sample_size_is_positive():
    result = sample_size_per_group(0.04, 0.008)

    assert isinstance(result, int)
    assert result > 0


def test_srm_equal_groups():
    assert srm_check(5000, 5000) == 1.0


def test_proportion_test_conversion_rates():
    result = proportion_test(200, 5000, 250, 5000)

    assert result["rate_a"] == 0.04
    assert result["rate_b"] == 0.05
    assert result["diff"] == 0.01
    assert 0 <= result["p_value"] <= 1


# =========================
# FORECAST TESTS (3)
# =========================

def test_time_split():
    df = pd.DataFrame({
        "orders": list(range(1, 21))
    })

    train, test = time_split(df, test_weeks=4)

    assert len(train) == 16
    assert len(test) == 4
    assert train["orders"].iloc[-1] == 16
    assert test["orders"].iloc[0] == 17


def test_forecast_mae():
    assert mae([100, 200, 300], [90, 210, 280]) == 13.3


def test_forecast_mape():
    assert forecast_mape([100, 200], [90, 220]) == 10.0
