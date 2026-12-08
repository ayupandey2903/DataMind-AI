import numpy as np
import pandas as pd


def treat_outliers(
    dataframe: pd.DataFrame,
    column: str,
    method: str = "cap"
):
    # Validate the selected column
    if column not in dataframe.columns:
        raise ValueError("Column does not exist")

    if not pd.api.types.is_numeric_dtype(dataframe[column]):
        raise ValueError("Column must be numerical")

    # Validate treatment method
    if method not in {"cap", "trim", "winsor", "none"}:
        raise ValueError("Invalid treatment method")

    # Preserve the original dataset
    cleaned = dataframe.copy()

    # Prepare finite numerical observations
    series = cleaned[column].astype(float)

    if np.isinf(series).any():
        raise ValueError("Handle infinite values first")

    valid = series.dropna()

    # Ensure data is available
    if valid.empty:
        raise ValueError("No valid numerical values")

    # Calculate boundaries
    if method == "winsor":
        lower = valid.quantile(0.05)
        upper = valid.quantile(0.95)

    else:
        q1 = valid.quantile(0.25)
        q3 = valid.quantile(0.75)

        iqr = q3 - q1

        lower = q1 - 1.5 * iqr
        upper = q3 + 1.5 * iqr

    # Identify extreme observations
    mask = (
        (series < lower) |
        (series > upper)
    )

    outlier_count = int(mask.sum())

    # Apply selected treatment
    if method in {"cap", "winsor"}:
        cleaned[column] = series.clip(
            lower=lower,
            upper=upper
        )

    elif method == "trim":
        cleaned = cleaned.loc[~mask].copy()

    # Reset the index
    cleaned = cleaned.reset_index(drop=True)

    # Generate treatment report
    report = {
        "column": column,
        "method": method,
        "lower_bound": float(lower),
        "upper_bound": float(upper),
        "outliers_detected": outlier_count,
        "original_rows": len(dataframe),
        "remaining_rows": len(cleaned),
        "removed_rows": len(dataframe) - len(cleaned),
        "modified_values": (
            outlier_count
            if method in {"cap", "winsor"}
            else 0
        )
    }

    return cleaned, report
