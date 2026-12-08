import numpy as np
import pandas as pd

from services.statistics_service import (
    generate_correlation,
    generate_distribution_profile
)


# Generate numerical histogram
def generate_histogram(series, bins=10):

    values = series.replace(
        [np.inf, -np.inf], np.nan
    ).dropna()

    if values.empty:
        return []

    counts, edges = np.histogram(
        values,
        bins=bins
    )

    return [
        {
            "lower": float(edges[i]),
            "upper": float(edges[i + 1]),
            "frequency": int(counts[i])
        }
        for i in range(len(counts))
    ]


# Generate categorical frequencies
def generate_frequencies(series):

    frequencies = series.value_counts()

    return [
        {
            "category": str(category),
            "count": int(count)
        }
        for category, count
        in frequencies.head(20).items()
    ]


# Perform grouped statistical analysis
def generate_grouped_analysis(
    dataframe,
    group_column,
    numeric_column
):

    if group_column not in dataframe.columns:
        raise ValueError("Invalid grouping column")

    if numeric_column not in dataframe.columns:
        raise ValueError("Invalid numerical column")

    if group_column == numeric_column:
        raise ValueError("Select different columns")

    if not pd.api.types.is_numeric_dtype(
        dataframe[numeric_column]
    ):
        raise ValueError("Column must be numerical")

    data = dataframe[
        [group_column, numeric_column]
    ].copy()

    data[numeric_column] = data[
        numeric_column
    ].replace([np.inf, -np.inf], np.nan)

    grouped = (
        data.groupby(
            group_column,
            dropna=False
        )[numeric_column]
        .agg(["count", "mean", "min", "max"])
        .reset_index()
    )

    return grouped.to_json(orient="records")


# Generate complete exploratory analysis
def generate_eda(dataframe: pd.DataFrame):

    numeric_data = dataframe.select_dtypes(
        include="number"
    )

    categorical_data = dataframe.select_dtypes(
        include=["object", "string", "category", "bool"]
    )

    histograms = {}
    frequencies = {}

    for column in numeric_data.columns:
        histograms[str(column)] = generate_histogram(
            numeric_data[column]
        )

    for column in categorical_data.columns:
        frequencies[str(column)] = generate_frequencies(
            categorical_data[column]
        )

    return {
        "unique_values": {
            str(column): int(count)
            for column, count
            in dataframe.nunique().items()
        },
        "histograms": histograms,
        "categorical_frequencies": frequencies,
        "correlation_matrix": generate_correlation(
            dataframe
        ),
        "distribution_profiles": generate_distribution_profile(
            dataframe
        )
    }
def generate_scatter_data(
    dataframe: pd.DataFrame,
    x_column: str,
    y_column: str
):

    # Validate selected columns
    for column in (x_column, y_column):

        if column not in dataframe.columns:
            raise ValueError(f"Unknown column: {column}")

        if not pd.api.types.is_numeric_dtype(
            dataframe[column]
        ):
            raise ValueError(
                f"{column} must be numerical"
            )

    if x_column == y_column:
        raise ValueError("Select two different columns")

    # Select the required columns
    data = dataframe[[x_column, y_column]].copy()

    # Remove invalid observations
    data = data.replace(
        [np.inf, -np.inf], np.nan
    ).dropna()

    total_points = len(data)

    # Limit the number of points
    if total_points > 1000:
        data = data.sample(
            n=1000,
            random_state=42
        )

    # Generate coordinate pairs
    points = [
        {
            "x": float(x),
            "y": float(y)
        }
        for x, y in data.itertuples(
            index=False,
            name=None
        )
    ]

    return {
        "x_column": x_column,
        "y_column": y_column,
        "total_points": total_points,
        "displayed_points": len(points),
        "points": points
    }
