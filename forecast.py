
import pandas as pd
import numpy as np
import statsmodels.formula.api as smf
import matplotlib.pyplot as plt
import os
import sys

FORMULA = "orders ~ week_no + festival + ad_spend_k + discount_pct"
NO_FESTIVAL = "orders ~ week_no + ad_spend_k + discount_pct"


def load_weekly(path="data/weekly_orders.csv"):
    df = pd.read_csv(path, parse_dates=["week_start"])
    df["week_no"] = range(1, len(df) + 1)
    return df


def time_split(df, test_weeks=16):
    train = df.iloc[:-test_weeks].copy()
    test = df.iloc[-test_weeks:].copy()
    return train, test


def fit_model(train, formula=FORMULA):
    model = smf.ols(formula, data=train).fit()
    return model


def coef_table(results):
    confidence = results.conf_int()

    table = pd.DataFrame({
        "coef": results.params,
        "ci_low": confidence[0],
        "ci_high": confidence[1],
        "p_value": results.pvalues
    })

    return table.round(3)


def baseline_forecast(train, test):
    average_orders = train["orders"].tail(8).mean()

    predictions = pd.Series(
        average_orders,
        index=test.index
    )

    return predictions



def mae(actual, predicted):
    return round(
        np.mean(np.abs(np.array(actual) - np.array(predicted))),
        1
    )


def mape(actual, predicted):
    actual = np.array(actual)
    predicted = np.array(predicted)

    return round(
        np.mean(np.abs((actual - predicted) / actual)) * 100,
        1
    )



def what_if(results, week_no, festival, ad_spend_k, discount_pct):
    row = pd.DataFrame([{
        "week_no": week_no,
        "festival": festival,
        "ad_spend_k": ad_spend_k,
        "discount_pct": discount_pct
    }])

    prediction = results.get_prediction(row).summary_frame(alpha=0.05)

    forecast = round(prediction["mean"].iloc[0])
    low = round(prediction["obs_ci_lower"].iloc[0])
    high = round(prediction["obs_ci_upper"].iloc[0])

    return forecast, low, high


def main(argv=None):
    # Load and split data
    df = load_weekly()
    train, test = time_split(df)

    print("Training weeks:", len(train))
    print("Testing weeks:", len(test))

    # Train the main model
    model = fit_model(train)

    print("\nR-squared:", round(model.rsquared, 3))

    print("\nCoefficient Table:")
    print(coef_table(model))

    # Predictions on test data
    model_predictions = model.predict(test)
    baseline_predictions = baseline_forecast(train, test)

    print("\nModel MAE:", mae(test["orders"], model_predictions))
    print("Baseline MAE:", mae(test["orders"], baseline_predictions))

    print("\nModel MAPE:", mape(test["orders"], model_predictions), "%")
    print("Baseline MAPE:", mape(test["orders"], baseline_predictions), "%")

    # Model without festival variable
    no_festival_model = fit_model(train, formula=NO_FESTIVAL)

    print(
        "\nAd spend coefficient without festival:",
        round(no_festival_model.params["ad_spend_k"], 3)
    )

    # Train using all available data for Pongal 2026
    full_model = fit_model(df)

    print(
        "\nPongal 2026 forecast (orders, lower, upper):",
        what_if(full_model, 107, 1, 25, 15)
    )

    # Create output directory
    os.makedirs("out", exist_ok=True)

    # Generate forecast chart
    plt.figure(figsize=(12, 6))

    plt.plot(
        df["week_start"],
        df["orders"],
        label="Actual orders"
    )

    plt.plot(
        test["week_start"],
        model_predictions,
        label="Model forecast",
        marker="o"
    )

    plt.plot(
        test["week_start"],
        baseline_predictions,
        label="Baseline forecast",
        linestyle="--"
    )

    plt.title("Weekly Orders: Actual vs Forecast")
    plt.xlabel("Week")
    plt.ylabel("Orders")
    plt.legend()
    plt.xticks(rotation=45)
    plt.tight_layout()

    plt.savefig("out/forecast.png")
    plt.close()

    print("\nForecast chart saved to out/forecast.png")

    return 0


if __name__ == "__main__":
    sys.exit(main())
