from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

try:
    from statsmodels.tsa.holtwinters import ExponentialSmoothing
    HAS_STATSMODELS = True
except ImportError:
    HAS_STATSMODELS = False


# Portable output directory aligned with src/aggregation.py
RESULTS_PATH = Path(__file__).resolve().parents[1] / "results"


def _normalize_period_freq(freq):
    """
    Function: _normalize_period_freq

    Purpose:
        Map pandas timestamp/offset frequency aliases to a valid
        `Period.to_period` frequency string.

    Input:
        freq: Pandas frequency alias string (e.g., "MS", "ME", "M", "W").

    Output:
        Normalized frequency string compatible with `dt.to_period`.
    """
    f = str(freq).strip()
    if f.upper() in ("M", "ME", "MS"):
        return "M"
    return f


def aggregate_time_series(df, date_col="Review_Date", score_col="Reviewer_Score", freq="MS"):
    """
    Function: aggregate_time_series

    Purpose:
        Construct a chronological time series of hotel review activity
        and customer satisfaction from cleaned review records.

    Input:
        df: pandas DataFrame containing review dates and reviewer scores.
        date_col: Name of the date column (default: "Review_Date").
        score_col: Name of the satisfaction score column (default: "Reviewer_Score").
        freq: Pandas offset alias for time aggregation (default: "MS" for month start).

    Output:
        pandas DataFrame indexed by period start timestamp with columns:
        - review_count: Number of reviews in the period
        - mean_score: Mean reviewer score in the period
        - median_score: Median reviewer score in the period
        - days_observed: Number of distinct review days in the period
        - is_missing_period: Boolean flag for missing periods
    """
    work = df[[date_col, score_col]].copy()
    work[date_col] = pd.to_datetime(work[date_col], errors="coerce")
    work[score_col] = pd.to_numeric(work[score_col], errors="coerce")
    work = work.dropna(subset=[date_col, score_col]).sort_values(date_col)

    period_freq = _normalize_period_freq(freq)
    period_index = work[date_col].dt.to_period(period_freq).dt.to_timestamp()
    grouped = (
        work.groupby(period_index)[score_col]
        .agg(
            review_count="count",
            mean_score="mean",
            median_score="median",
        )
    )

    distinct_days = (
        work.groupby([period_index, work[date_col].dt.date])
        .size()
        .reset_index(level=1, name="daily_n")
        .groupby(level=0)["daily_n"]
        .count()
    )

    ts = grouped.join(distinct_days.rename("days_observed")).sort_index()

    # Reindex across the full calendar range so missing periods are explicit
    full_idx = pd.date_range(start=ts.index.min(), end=ts.index.max(), freq=freq)
    ts = ts.reindex(full_idx)
    ts.index.name = "period_start"
    ts["review_count"] = ts["review_count"].fillna(0).astype(int)
    ts["days_observed"] = ts["days_observed"].fillna(0).astype(int)
    ts["is_missing_period"] = ts["mean_score"].isna()

    return ts


def handle_boundary_periods(ts, drop_incomplete_edges=True, min_days_threshold=15):
    """
    Function: handle_boundary_periods

    Purpose:
        Flag or exclude incomplete boundary periods (such as partial first
        and last months) and handle any missing time bins explicitly.

    Input:
        ts: pandas DataFrame returned by aggregate_time_series.
        drop_incomplete_edges: Whether to remove incomplete first/last periods
            when they do not cover full calendar days (default: True).
        min_days_threshold: Minimum observed days used to flag partial periods
            (default: 15).

    Output:
        pandas DataFrame with clean chronological continuity and explicit
        metadata columns (`is_incomplete_period`, `was_interpolated`).
    """
    out = ts.copy().sort_index()
    days_in_month = out.index.to_series().dt.days_in_month
    out["is_incomplete_period"] = (
        (out["days_observed"] < days_in_month)
        | (out["days_observed"] < min_days_threshold)
    )
    out["was_interpolated"] = False

    if drop_incomplete_edges and len(out) > 2:
        first_idx = out.index[0]
        last_idx = out.index[-1]
        edges_to_drop = []

        first_days_expected = (first_idx + pd.offsets.MonthEnd(0)).day
        if out.loc[first_idx, "days_observed"] < first_days_expected:
            edges_to_drop.append(first_idx)

        last_days_expected = (last_idx + pd.offsets.MonthEnd(0)).day
        if out.loc[last_idx, "days_observed"] < last_days_expected:
            edges_to_drop.append(last_idx)

        if edges_to_drop:
            out = out.drop(index=edges_to_drop)

    # Interpolate internal gaps strictly in chronological order without future leakage
    missing_mask = out["mean_score"].isna()
    if missing_mask.any():
        out.loc[missing_mask, "was_interpolated"] = True
        out["mean_score"] = out["mean_score"].interpolate(method="time", limit_area="inside")
        out["median_score"] = out["median_score"].interpolate(method="time", limit_area="inside")

    return out


def split_chronological_series(ts, test_size=4, target_col="mean_score"):
    """
    Function: split_chronological_series

    Purpose:
        Split a time series strictly in chronological order into training
        and test sets without shuffling or future leakage.

    Input:
        ts: pandas DataFrame containing the time series.
        test_size: Number of trailing periods reserved for evaluation (default: 4).
        target_col: Column name to forecast (default: "mean_score").

    Output:
        Tuple `(train_series, test_series)` as pandas Series ordered by date.
    """
    series = ts[target_col].dropna().sort_index()
    if len(series) <= test_size + 2:
        raise ValueError(
            f"Time series length ({len(series)}) is too short for test_size={test_size}."
        )

    split_point = len(series) - test_size
    train_series = series.iloc[:split_point]
    test_series = series.iloc[split_point:]
    return train_series, test_series


def forecast_satisfaction(train_series, horizon=4, method="auto"):
    """
    Function: forecast_satisfaction

    Purpose:
        Fit a forecasting model on historical training data only and generate
        both test-aligned predictions and a post-sample horizon forecast,
        alongside a naive last-value baseline.

    Input:
        train_series: pandas Series of historical training values indexed by date.
        horizon: Number of future periods to forecast beyond the series (default: 4).
        method: Forecasting strategy ("auto", "holt_linear", "ses", or "naive").

    Output:
        Dictionary containing:
        - "model_name": Selected model label
        - "train_series": Training Series
        - "predict_fn": Callable `predict(steps)` returning a pandas Series
        - "future_forecast": pandas Series of length `horizon` after series end
    """
    train_clean = train_series.dropna().sort_index().astype(float)
    last_val = float(train_clean.iloc[-1])
    freq = pd.infer_freq(train_clean.index) or "MS"
    future_index = pd.date_range(
        start=train_clean.index[-1],
        periods=horizon + 1,
        freq=freq,
    )[1:]

    if method == "naive" or not HAS_STATSMODELS or len(train_clean) < 4:
        def predict_naive(steps, index=None):
            if index is None:
                idx = pd.date_range(
                    start=train_clean.index[-1],
                    periods=steps + 1,
                    freq=freq,
                )[1:]
            else:
                idx = index
            return pd.Series(np.repeat(last_val, len(idx)), index=idx, name="forecast")

        return {
            "model_name": "Naive Last-Value Baseline",
            "train_series": train_clean,
            "predict_fn": predict_naive,
            "future_forecast": predict_naive(horizon, future_index),
        }

    # Use damped trend exponential smoothing when enough observations exist;
    # otherwise fall back to simple exponential smoothing.
    use_trend = method in ("auto", "holt_linear") and len(train_clean) >= 8
    if use_trend:
        fitted = ExponentialSmoothing(
            train_clean,
            trend="add",
            damped_trend=True,
            seasonal=None,
            initialization_method="estimated",
        ).fit(optimized=True)
        model_label = "Damped Holt Exponential Smoothing"
    else:
        fitted = ExponentialSmoothing(
            train_clean,
            trend=None,
            seasonal=None,
            initialization_method="estimated",
        ).fit(optimized=True)
        model_label = "Simple Exponential Smoothing"

    def predict_sm(steps, index=None):
        raw_fc = fitted.forecast(steps)
        vals = np.clip(np.asarray(raw_fc, dtype=float), 0.0, 10.0)
        if index is not None and len(index) == len(vals):
            return pd.Series(vals, index=index, name="forecast")
        return pd.Series(vals, index=raw_fc.index, name="forecast")

    return {
        "model_name": model_label,
        "train_series": train_clean,
        "predict_fn": predict_sm,
        "future_forecast": predict_sm(horizon, future_index),
    }


def evaluate_forecast(actual, predicted):
    """
    Function: evaluate_forecast

    Purpose:
        Compute standard point-forecast error metrics (MAE and RMSE)
        between actual observed values and predicted values.

    Input:
        actual: Sequence or pandas Series of actual observed values.
        predicted: Sequence or pandas Series of forecasted values.

    Output:
        Dictionary with keys "mae", "rmse", and "n_obs".
    """
    y_true = np.asarray(actual, dtype=float)
    y_pred = np.asarray(predicted, dtype=float)

    if len(y_true) == 0 or len(y_true) != len(y_pred):
        raise ValueError("actual and predicted must be non-empty and of equal length.")

    errors = y_true - y_pred
    mae = float(np.mean(np.abs(errors)))
    rmse = float(np.sqrt(np.mean(errors ** 2)))

    return {
        "mae": round(mae, 4),
        "rmse": round(rmse, 4),
        "n_obs": int(len(y_true)),
    }


def run_forecasting_pipeline(
    df,
    test_size=4,
    horizon=4,
    freq="MS",
    drop_incomplete_edges=True,
):
    """
    Function: run_forecasting_pipeline

    Purpose:
        Execute end-to-end Query 3 temporal aggregation, chronological
        splitting, naive baseline vs. exponential smoothing comparison,
        evaluation and future horizon forecasting.

    Input:
        df: pandas DataFrame containing cleaned hotel reviews.
        test_size: Number of trailing historical periods in test set (default: 4).
        horizon: Number of future periods forecast after the dataset end (default: 4).
        freq: Time frequency alias (default: "MS").
        drop_incomplete_edges: Exclude incomplete boundary months (default: True).

    Output:
        Dictionary containing:
        - "series_df": Aggregated & boundary-handled time series DataFrame
        - "train_series": Training Series
        - "test_series": Test Series
        - "test_pred_model": Test predictions from smoothing model
        - "test_pred_naive": Test predictions from naive last-value baseline
        - "future_forecast_model": Future forecast Series from smoothing model
        - "future_forecast_naive": Future forecast Series from naive baseline
        - "metrics_model": Dict of MAE and RMSE for smoothing model
        - "metrics_naive": Dict of MAE and RMSE for naive baseline
        - "model_name": Name of the smoothing model
        - "forecast_table": DataFrame with columns Date, Actual, Forecast, Lower, Upper
    """
    ts = aggregate_time_series(df, freq=freq)
    clean_ts = handle_boundary_periods(ts, drop_incomplete_edges=drop_incomplete_edges)
    train_s, test_s = split_chronological_series(clean_ts, test_size=test_size)

    sm_bundle = forecast_satisfaction(train_s, horizon=horizon, method="auto")
    naive_bundle = forecast_satisfaction(train_s, horizon=horizon, method="naive")

    test_pred_model = sm_bundle["predict_fn"](len(test_s), index=test_s.index)
    test_pred_naive = naive_bundle["predict_fn"](len(test_s), index=test_s.index)

    metrics_model = evaluate_forecast(test_s, test_pred_model)
    metrics_naive = evaluate_forecast(test_s, test_pred_naive)

    # Fit on full clean series for post-sample horizon projection
    full_series = clean_ts["mean_score"].dropna().sort_index()
    full_sm = forecast_satisfaction(full_series, horizon=horizon, method="auto")
    full_naive = forecast_satisfaction(full_series, horizon=horizon, method="naive")

    future_model = full_sm["future_forecast"]
    future_naive = full_naive["future_forecast"]

    # Approximate uncertainty band from historical test RMSE
    sigma = max(float(metrics_model["rmse"]), 0.02)

    hist_df = pd.DataFrame({
        "Date": full_series.index.strftime("%Y-%m-%d"),
        "Actual": np.round(full_series.values, 4),
        "Forecast": np.nan,
        "Lower": np.nan,
        "Upper": np.nan,
    })

    # Populate test predictions and approximate bounds on test rows
    test_dates = set(test_s.index.strftime("%Y-%m-%d"))
    test_map = dict(zip(test_pred_model.index.strftime("%Y-%m-%d"), test_pred_model.values))
    for idx_row, r_date in enumerate(hist_df["Date"]):
        if r_date in test_dates and r_date in test_map:
            fc_val = float(test_map[r_date])
            hist_df.loc[idx_row, "Forecast"] = round(fc_val, 4)
            hist_df.loc[idx_row, "Lower"] = round(max(0.0, fc_val - sigma), 4)
            hist_df.loc[idx_row, "Upper"] = round(min(10.0, fc_val + sigma), 4)

    fut_df = pd.DataFrame({
        "Date": future_model.index.strftime("%Y-%m-%d"),
        "Actual": np.nan,
        "Forecast": np.round(future_model.values, 4),
        "Lower": np.round(np.clip(future_model.values - sigma, 0.0, 10.0), 4),
        "Upper": np.round(np.clip(future_model.values + sigma, 0.0, 10.0), 4),
    })

    forecast_table = pd.concat([hist_df, fut_df], ignore_index=True)

    print("\n--- QUERY 3: TEMPORAL FORECASTING EVALUATION ---")
    print(f"Model: {sm_bundle['model_name']} | Test MAE: {metrics_model['mae']} | Test RMSE: {metrics_model['rmse']}")
    print(f"Baseline: {naive_bundle['model_name']} | Test MAE: {metrics_naive['mae']} | Test RMSE: {metrics_naive['rmse']}")

    return {
        "series_df": clean_ts,
        "train_series": train_s,
        "test_series": test_s,
        "test_pred_model": test_pred_model,
        "test_pred_naive": test_pred_naive,
        "future_forecast_model": future_model,
        "future_forecast_naive": future_naive,
        "metrics_model": metrics_model,
        "metrics_naive": metrics_naive,
        "model_name": sm_bundle["model_name"],
        "forecast_table": forecast_table,
    }


def save_forecast_results(forecast_table, output_dir=RESULTS_PATH):
    """
    Function: save_forecast_results

    Purpose:
        Export Query 3 forecast outputs to `results/query3/forecast.csv`
        with Date, Actual, Forecast, Lower, and Upper columns for
        reproducibility and dashboard integration.

    Input:
        forecast_table: pandas DataFrame containing Date, Actual,
            Forecast, Lower, and Upper columns.
        output_dir: Base results folder Path (default: results/).

    Output:
        Path object pointing to `results/query3/forecast.csv`.
    """
    q3_dir = Path(output_dir) / "query3"
    q3_dir.mkdir(parents=True, exist_ok=True)
    output_path = q3_dir / "forecast.csv"
    forecast_table.to_csv(output_path, index=False)

    print("\n--- QUERY 3 RESULTS SAVED ---")
    print(f"Location: {output_path}")
    return output_path


def plot_forecast_results(forecast_bundle, output_dir=RESULTS_PATH):
    """
    Function: plot_forecast_results

    Purpose:
        Generate and save a visualization comparing historical satisfaction
        observations, test set predictions, and post-sample future forecasts.

    Input:
        forecast_bundle: Dictionary returned by run_forecasting_pipeline.
        output_dir: Destination folder Path (default: results/).

    Output:
        Path object pointing to the saved PNG chart
        (`results/q3_satisfaction_forecast.png`).
    """
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid")

    train_s = forecast_bundle["train_series"]
    test_s = forecast_bundle["test_series"]
    pred_test = forecast_bundle["test_pred_model"]
    fut_model = forecast_bundle["future_forecast_model"]
    metrics = forecast_bundle["metrics_model"]

    plt.figure(figsize=(12, 6))

    plt.plot(
        train_s.index,
        train_s.values,
        marker="o",
        color="steelblue",
        label="Historical Satisfaction (Train)",
    )
    plt.plot(
        test_s.index,
        test_s.values,
        marker="o",
        color="#2ca02c",
        label="Actual Satisfaction (Test)",
    )
    plt.plot(
        pred_test.index,
        pred_test.values,
        marker="s",
        linestyle="--",
        color="#ff7f0e",
        label=f"{forecast_bundle['model_name']} (Test Pred)",
    )
    plt.plot(
        fut_model.index,
        fut_model.values,
        marker="^",
        linestyle=":",
        linewidth=2.2,
        color="#d62728",
        label="Post-Dataset Forecast Horizon",
    )

    plt.title(
        f"Hotel Review Satisfaction Over Time & Forecast "
        f"(Test MAE={metrics['mae']:.3f}, RMSE={metrics['rmse']:.3f})"
    )
    plt.xlabel("Period")
    plt.ylabel("Mean Reviewer Score (0–10)")
    plt.xticks(rotation=45)
    plt.legend()
    plt.tight_layout()

    chart_path = out_dir / "q3_satisfaction_forecast.png"
    plt.savefig(chart_path, dpi=300)
    plt.show()
    plt.close()

    print("\n--- QUERY 3 VISUALIZATION SAVED ---")
    print(f"Location: {chart_path}")
    return chart_path