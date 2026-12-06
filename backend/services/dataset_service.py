import pandas as pd
from io import BytesIO
from pathlib import Path

from services.statistics_service import (
    generate_statistics,
    generate_correlation,
    detect_outliers
)


# Read uploaded datasets
def read_dataset(file_content: bytes, filename: str):

    extension = Path(filename).suffix.lower()

    if extension == ".csv":
        dataframe = pd.read_csv(BytesIO(file_content))

    elif extension == ".xlsx":
        dataframe = pd.read_excel(
            BytesIO(file_content),
            engine="openpyxl"
        )

    else:
        raise ValueError("Unsupported file format")

    return dataframe


# Generate dataset summary
def generate_summary(dataframe: pd.DataFrame):

    summary = {
        "rows": int(dataframe.shape[0]),

        "columns": int(dataframe.shape[1]),

        "column_names": [
            str(column) for column in dataframe.columns
        ],

        "data_types": dataframe.dtypes.astype(str).to_dict(),

        "missing_values": dataframe.isnull().sum().to_dict(),

        "total_missing_values": int(
            dataframe.isnull().sum().sum()
        ),

        "duplicate_rows": int(
            dataframe.duplicated().sum()
        ),

        "numeric_columns": dataframe.select_dtypes(
            include="number"
        ).columns.tolist(),

        "memory_usage_bytes": int(
            dataframe.memory_usage(deep=True).sum()
        )
    }

    # Statistical analysis
    summary["statistics"] = generate_statistics(dataframe)

    # Correlation analysis
    summary["correlation_matrix"] = generate_correlation(dataframe)

    # Outlier detection
    summary["outliers"] = detect_outliers(dataframe)

    return summary
