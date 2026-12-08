import pandas as pd
import numpy as np


# Convert numerical values into JSON-safe values
def safe_number(value):
    if pd.isna(value) or not np.isfinite(value):
        return None

    return round(float(value), 4)


# Generate descriptive statistics
def generate_statistics(dataframe: pd.DataFrame):

    numeric_data = dataframe.select_dtypes(include="number")
    numeric_data = numeric_data.replace(
        [np.inf, -np.inf], np.nan
    )

    statistics = {}

    for column in numeric_data.columns:

        series = numeric_data[column].dropna()
        mode_values = series.mode()

        statistics[str(column)] = {
            "count": int(series.count()),
            "mean": safe_number(series.mean()),
            "median": safe_number(series.median()),
            "mode": (
                safe_number(mode_values.iloc[0])
                if not mode_values.empty else None
            ),
            "minimum": safe_number(series.min()),
            "maximum": safe_number(series.max()),
            "variance": safe_number(series.var()),
            "standard_deviation": safe_number(series.std()),
            "q1": safe_number(series.quantile(0.25)),
            "q2": safe_number(series.quantile(0.50)),
            "q3": safe_number(series.quantile(0.75)),
            "skewness": safe_number(series.skew()),
            "kurtosis": safe_number(series.kurt())
        }

    return statistics


# Generate correlation matrix
def generate_correlation(dataframe: pd.DataFrame):

    numeric_data = dataframe.select_dtypes(include="number")
    numeric_data = numeric_data.replace(
        [np.inf, -np.inf], np.nan
    )

    correlation = numeric_data.corr()

    return {
        str(column): {
            str(index): safe_number(value)
            for index, value in values.items()
        }
        for column, values in correlation.items()
    }


# Detect outliers using the IQR method
def detect_outliers(dataframe: pd.DataFrame):

    numeric_data = dataframe.select_dtypes(include="number")
    numeric_data = numeric_data.replace(
        [np.inf, -np.inf], np.nan
    )

    results = {}

    for column in numeric_data.columns:

        series = numeric_data[column].dropna()

        q1 = series.quantile(0.25)
        q3 = series.quantile(0.75)

        iqr = q3 - q1

        lower_bound = q1 - 1.5 * iqr
        upper_bound = q3 + 1.5 * iqr

        outliers = series[
            (series < lower_bound) |
            (series > upper_bound)
        ]

        results[str(column)] = {
            "iqr": safe_number(iqr),
            "lower_bound": safe_number(lower_bound),
            "upper_bound": safe_number(upper_bound),
            "outlier_count": int(len(outliers)),
            "outlier_percentage": (
                round(len(outliers) / len(series) * 100, 2)
                if len(series) else 0
            )
        }

    return results

def generate_distribution_profile(dataframe: pd.DataFrame):

    profiles = {}

    for column in dataframe.select_dtypes(include="number"):

        series = dataframe[column].replace(
            [np.inf, -np.inf], np.nan
        ).dropna()

        skew = safe_number(series.skew())
        kurtosis = safe_number(series.kurt())

        if skew is None:
            shape = "insufficient_data"

        elif skew > 0.5:
            shape = "right_skewed"

        elif skew < -0.5:
            shape = "left_skewed"

        else:
            shape = "approximately_symmetric"

        profiles[str(column)] = {
            "valid_count": int(series.count()),
            "skewness": skew,
            "excess_kurtosis": kurtosis,
            "shape_hint": shape
        }

    return profiles
