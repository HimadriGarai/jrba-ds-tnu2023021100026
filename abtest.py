
import sys
import math
import pandas as pd

from statistics import NormalDist
from scipy.stats import chisquare, norm, ttest_ind


def load_experiment(path="data/experiment.csv"):
    """Load the A/B testing dataset."""
    return pd.read_csv(path)


def sample_size_per_group(p_base, mde, alpha=0.05, power=0.80):
    """Calculate required sample size for each group."""

    p1 = p_base
    p2 = p_base + mde
    p_avg = (p1 + p2) / 2

    z_alpha = NormalDist().inv_cdf(1 - alpha / 2)
    z_power = NormalDist().inv_cdf(power)

    numerator = (
        z_alpha * math.sqrt(2 * p_avg * (1 - p_avg))
        + z_power * math.sqrt(
            p1 * (1 - p1) + p2 * (1 - p2)
        )
    )

    return math.ceil((numerator / mde) ** 2)


def srm_check(n_a, n_b):
    """Check Sample Ratio Mismatch (SRM)."""

    result = chisquare([n_a, n_b])

    return round(result.pvalue, 4)


def proportion_test(conv_a, n_a, conv_b, n_b):
    """Compare conversion rates of group A and group B."""

    rate_a = conv_a / n_a
    rate_b = conv_b / n_b

    diff = rate_b - rate_a

    # Pooled conversion rate
    pooled = (conv_a + conv_b) / (n_a + n_b)

    # Standard error for hypothesis test
    se = math.sqrt(
        pooled * (1 - pooled) * (1 / n_a + 1 / n_b)
    )

    z = diff / se

    # Two-sided p-value
    p_value = 2 * norm.sf(abs(z))

    # Unpooled standard error for 95% confidence interval
    se_ci = math.sqrt(
        rate_a * (1 - rate_a) / n_a
        + rate_b * (1 - rate_b) / n_b
    )

    ci_low = diff - 1.96 * se_ci
    ci_high = diff + 1.96 * se_ci

    return {
        "rate_a": round(rate_a, 4),
        "rate_b": round(rate_b, 4),
        "diff": round(diff, 4),
        "z": round(z, 3),
        "p_value": round(p_value, 4),
        "ci_low": round(ci_low, 4),
        "ci_high": round(ci_high, 4)
    }


def test_groups(df):
    """Compare conversion rates between groups A and B."""

    a = df[df["group"] == "A"]
    b = df[df["group"] == "B"]

    n_a = len(a)
    n_b = len(b)

    conv_a = a["converted"].sum()
    conv_b = b["converted"].sum()

    return proportion_test(conv_a, n_a, conv_b, n_b)


def revenue_test(df):
    """Compare revenue per user using Welch's t-test."""

    a = df[df["group"] == "A"]["revenue"]
    b = df[df["group"] == "B"]["revenue"]

    result = ttest_ind(b, a, equal_var=False)

    return {
        "mean_a": round(a.mean(), 2),
        "mean_b": round(b.mean(), 2),
        "t": round(result.statistic, 3),
        "p_value": round(result.pvalue, 4)
    }


def segment_report(df, by="device"):
    """Compare conversion rates across device segments."""

    results = []

    segments = sorted(df[by].dropna().unique())

    for segment in segments:
        subset = df[df[by] == segment]

        a = subset[subset["group"] == "A"]
        b = subset[subset["group"] == "B"]

        n_a = len(a)
        n_b = len(b)

        conv_a = a["converted"].sum()
        conv_b = b["converted"].sum()

        test = proportion_test(
            conv_a, n_a, conv_b, n_b
        )

        results.append({
            by: segment,
            "users_a": n_a,
            "users_b": n_b,
            "rate_a_pct": round(test["rate_a"] * 100, 2),
            "rate_b_pct": round(test["rate_b"] * 100, 2),
            "diff_pts": round(test["diff"] * 100, 2),
            "p_value": round(float(test["p_value"]), 4)
        })

    report = pd.DataFrame(results).set_index(by)

    # Bonferroni correction
    n_segments = len(report)

    report["p_bonferroni"] = (
        report["p_value"] * n_segments
    ).clip(upper=1).round(4)

    return report


def main(argv=None):
    """Run the complete A/B testing analysis."""

    df = load_experiment()

    # Count users in each group
    n_a = len(df[df["group"] == "A"])
    n_b = len(df[df["group"] == "B"])

    print(f"Users: A {n_a}, B {n_b} "
          f"(SRM p-value {srm_check(n_a, n_b):.4f})")

    # Sample size calculation
    needed = sample_size_per_group(0.04, 0.008)

    print(f"Needed per group for a 0.8-point lift from 4%: {needed}")

    # Conversion test
    conversion = test_groups(df)

    print(
        f"Conversion: A {conversion['rate_a']*100:.2f}%, "
        f"B {conversion['rate_b']*100:.2f}%, "
        f"lift {conversion['diff']*100:+.2f} points "
        f"(95% CI {conversion['ci_low']*100:+.2f} "
        f"to {conversion['ci_high']*100:+.2f})"
    )

    print(
        f"z = {conversion['z']:.3f}, "
        f"p-value = {conversion['p_value']:.4f}"
    )

    # Revenue test
    revenue = revenue_test(df)

    print(
        f"Revenue per user: A Rs {revenue['mean_a']:.2f}, "
        f"B Rs {revenue['mean_b']:.2f} "
        f"(Welch p-value {revenue['p_value']:.4f})"
    )

    # Device segment report
    print(segment_report(df, by="device").to_string())

    return 0


if __name__ == "__main__":
    sys.exit(main())