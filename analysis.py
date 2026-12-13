
import pandas as pd
import numpy as np
import sqlite3
import matplotlib.pyplot as plt
import os
import sys


def load_raw(path):
    """Read the CSV file without automatically converting data types."""
    return pd.read_csv(path, dtype=str, keep_default_na=False)


# AI-assisted (ChatGPT), checked by me.
def clean_orders(raw):
    """Clean order data by applying rules R1 to R8."""

    # Create a copy so the original DataFrame remains unchanged.
    df = raw.copy()

    # R1: Remove leading and trailing spaces from every value.
    for col in df.columns:
        df[col] = df[col].str.strip()

    # R2: Standardize category and payment.
    df["category"] = df["category"].str.title()
    df["payment"] = df["payment"].str.upper()

    # R3: Convert unit_price into an integer.
    df["unit_price"] = (
        df["unit_price"]
        .str.replace("Rs", "", regex=False)
        .str.replace(",", "", regex=False)
        .str.strip()
        .astype(int)
    )

    # R4: Convert both date formats into pandas datetime.
    dates = pd.to_datetime(
        df["order_date"],
        format="%Y-%m-%d",
        errors="coerce"
    )

    missing_dates = dates.isna()

    dates.loc[missing_dates] = pd.to_datetime(
        df.loc[missing_dates, "order_date"],
        format="%d-%m-%Y",
        errors="coerce"
    )

    df["order_date"] = dates

    # R5: Convert Yes/No into 1/0.
    df["delivered_late"] = (
        df["delivered_late"].str.lower().map({"yes": 1, "no": 0})
    )

    df["returned"] = (
        df["returned"].str.lower().map({"yes": 1, "no": 0})
    )

    # R6: Remove duplicate order IDs, keeping the first.
    df = df.drop_duplicates(subset="order_id", keep="first")

    # R7: Remove invalid quantities and convert to integer.
    df["quantity"] = pd.to_numeric(
        df["quantity"], errors="coerce"
    )

    df = df[df["quantity"] >= 1].copy()
    df["quantity"] = df["quantity"].astype(int)

    # R8: Calculate revenue.
    df["revenue"] = (
        df["quantity"] * df["unit_price"]
    ).astype(int)

    # Return original columns followed by revenue.
    df = df[list(raw.columns) + ["revenue"]]

    # Reset index.
    df = df.reset_index(drop=True)

    return df


# AI-assisted (ChatGPT), checked by me.
def kpis(df):
    """Calculate key business performance indicators."""

    orders = len(df)

    customers = df["customer_id"].nunique()

    revenue = int(df["revenue"].sum())

    aov = round(revenue / orders, 2) if orders else 0

    # Count customers who placed at least 2 orders.
    customer_orders = df.groupby("customer_id").size()

    repeat_customers = (customer_orders >= 2).sum()

    repeat_customer_pct = round(
        (repeat_customers / customers) * 100, 1
    ) if customers else 0

    late_pct = round(df["delivered_late"].mean() * 100, 1)

    return_pct = round(df["returned"].mean() * 100, 1)

    return {
        "orders": orders,
        "customers": customers,
        "revenue": revenue,
        "aov": aov,
        "repeat_customer_pct": repeat_customer_pct,
        "late_pct": late_pct,
        "return_pct": return_pct
    }

# AI-assisted (ChatGPT), checked by me.
def late_rate_table(df):
    """Calculate late delivery percentage by courier and zone."""

    zones = ["Tamil Nadu", "Other South", "Rest of India"]

    table = (
        df.groupby(["courier", "zone"])["delivered_late"]
        .mean()
        .mul(100)
        .round(1)
        .unstack()
    )

    table = table.reindex(columns=zones)

    table["All"] = (
        df.groupby("courier")["delivered_late"]
        .mean()
        .mul(100)
        .round(1)
    )

    table = table.sort_index()

    return table

if __name__ == "__main__":
    raw = load_raw("data/orders.csv")
    clean = clean_orders(raw)

    print("KPI Results:")
    result = kpis(clean)

    for key, value in result.items():
        print(f"{key}: {value}")


# AI-assisted (ChatGPT), checked by me.
def run_queries(df, sql_path="queries.sql"):
    """Load clean data into SQLite and run named SQL queries."""

    con = sqlite3.connect(":memory:")

    table = df.copy()
    table["order_date"] = table["order_date"].dt.strftime("%Y-%m-%d")
    table.to_sql("orders", con, index=False)

    results, name, lines = {}, None, []

    for line in open(sql_path, encoding="utf-8").read().splitlines() + ["-- name: END"]:
        if line.strip().lower().startswith("-- name:"):
            if name and "".join(lines).strip():
                results[name] = pd.read_sql_query("\n".join(lines), con)

            name, lines = line.split(":", 1)[1].strip(), []
        else:
            lines.append(line)

    con.close()
    return results


# AI-assisted (ChatGPT), checked by me.
def main(argv=None):
    """Run Task 1 analysis and generate output files."""

    if argv is None:
        argv = sys.argv[1:]

    path = argv[0] if argv else "data/orders.csv"

    raw = load_raw(path)
    clean = clean_orders(raw)

    metrics = kpis(clean)
    late_table = late_rate_table(clean)
    sql_results = run_queries(clean)

    os.makedirs("out", exist_ok=True)

    # Save cleaned data with YYYY-MM-DD dates
    clean.to_csv(
        "out/orders_clean.csv",
        index=False,
        date_format="%Y-%m-%d"
    )

    # Monthly revenue chart
    monthly = sql_results["monthly_summary"]

    plt.figure(figsize=(10, 5))
    plt.bar(monthly["month"], monthly["revenue"])
    plt.title("Monthly Revenue")
    plt.xlabel("Month")
    plt.ylabel("Revenue (Rs)")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig("out/monthly_revenue.png")
    plt.close()

    # Late delivery chart
    plt.figure(figsize=(9, 5))
    late_table.plot(kind="bar", figsize=(9, 5))
    plt.title("Late Delivery Rate by Courier and Zone")
    plt.xlabel("Courier")
    plt.ylabel("Late Delivery (%)")
    plt.xticks(rotation=0)
    plt.tight_layout()
    plt.savefig("out/late_by_courier.png")
    plt.close()

    # Print exactly six required lines
    print(f"Raw rows: {len(raw)}")
    print(f"Clean rows: {len(clean)}")
    print(f"Revenue: Rs {metrics['revenue']}")
    print(f"Average order value: Rs {metrics['aov']:.2f}")
    print(f"Repeat customers: {metrics['repeat_customer_pct']:.1f}%")
    print(f"Late deliveries: {metrics['late_pct']:.1f}%")

    return 0


if __name__ == "__main__":
    sys.exit(main())
