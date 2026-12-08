import pandas as pd
from services.outlier_service import treat_outliers


def clean_dataset(
    dataframe: pd.DataFrame,
    remove_duplicates: bool = False,
    text_columns: tuple = (),
    numeric_columns: tuple = (),
    fill_numeric: bool = False,
    fill_categorical: bool = False,
    outlier_column: str | None = None,
    outlier_method: str = "none"
):
    cleaned = dataframe.copy()

    before_rows = len(cleaned)
    before_missing = int(cleaned.isna().sum().sum())

    # Validate selected columns
    for column in (*text_columns, *numeric_columns):
        if column not in cleaned.columns:
            raise ValueError(f"Unknown column: {column}")

    if set(text_columns) & set(numeric_columns):
        raise ValueError("Column selected for two conversions")

    # Standardize selected text columns
    for column in text_columns:
        cleaned[column] = (
            cleaned[column].astype("string")
            .str.strip()
            .str.replace(r"\s+", " ", regex=True)
            .str.upper()
            .replace("", pd.NA)
        )

    # Convert selected columns into numbers
    for column in numeric_columns:
        cleaned[column] = pd.to_numeric(
            cleaned[column], errors="coerce"
        )

    # Remove duplicate rows
    if remove_duplicates:
        cleaned = cleaned.drop_duplicates()

    duplicate_rows_removed = before_rows - len(cleaned)
    missing_filled = 0

    # Handle missing numerical values
    if fill_numeric:
        for column in cleaned.select_dtypes(include="number"):
            series = cleaned[column]

            if series.notna().any():
                missing_filled += int(series.isna().sum())

                cleaned[column] = series.astype(float).fillna(
                    series.median()
                )

    # Handle missing categorical values
    if fill_categorical:
        for column in cleaned.select_dtypes(
            include=["object", "string", "category"]
        ):
            series = cleaned[column]
            modes = series.mode(dropna=True)

            if not modes.empty:
                missing_filled += int(series.isna().sum())
                cleaned[column] = series.fillna(modes.iloc[0])

    # Optional outlier treatment
    outlier_report = None

    if outlier_method != "none":
        if outlier_column is None:
            raise ValueError("Select an outlier column")

        cleaned, outlier_report = treat_outliers(
            cleaned, outlier_column, outlier_method
        )

    # Reset row labels
    cleaned = cleaned.reset_index(drop=True)

    # Generate cleaning report
    report = {
        "original_rows": before_rows,
        "remaining_rows": len(cleaned),
        "duplicates_removed": duplicate_rows_removed,
        "missing_before": before_missing,
        "missing_after": int(cleaned.isna().sum().sum()),
        "missing_filled": missing_filled,
        "outlier_treatment": outlier_report
    }

    return cleaned, report
