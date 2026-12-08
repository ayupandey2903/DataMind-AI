import json
from pathlib import Path
from typing import Literal

from fastapi import (
    APIRouter,
    UploadFile,
    File,
    HTTPException,
    Form
)
from fastapi.responses import Response

from services.dataset_service import (
    read_dataset,
    generate_summary
)

from services.cleaning_service import clean_dataset

from services.eda_service import (
    generate_eda,
    generate_grouped_analysis,
    generate_scatter_data
)


# Initialize dataset router
router = APIRouter(
    prefix="/datasets",
    tags=["Datasets"]
)


# File validation configuration
MAX_FILE_SIZE = 10 * 1024 * 1024

ALLOWED_EXTENSIONS = {".csv", ".xlsx"}


# ==========================================
# REUSABLE HELPER FUNCTIONS
# ==========================================


# Read and validate uploaded file
def read_uploaded_dataframe(file: UploadFile):

    try:
        filename = file.filename or ""
        extension = Path(filename).suffix.lower()

        if extension not in ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=400,
                detail="Only CSV and XLSX files are allowed"
            )

        content = file.file.read(MAX_FILE_SIZE + 1)

        if len(content) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail="File size exceeds 10 MB"
            )

        if not content:
            raise HTTPException(
                status_code=400,
                detail="Uploaded file is empty"
            )

        try:
            dataframe = read_dataset(content, filename)

        except Exception:
            raise HTTPException(
                status_code=400,
                detail="Unable to read the dataset"
            )

        return dataframe, filename, len(content)

    finally:
        file.file.close()


# Convert comma-separated column names
def parse_columns(value: str):

    return tuple(
        column.strip()
        for column in value.split(",")
        if column.strip()
    )


# ==========================================
# ENDPOINT 1: DATASET UPLOAD
# ==========================================


@router.post("/upload")
def upload_dataset(file: UploadFile = File(...)):

    dataframe, filename, file_size = (
        read_uploaded_dataframe(file)
    )

    try:
        summary = generate_summary(dataframe)

        return {
            "message": "Dataset uploaded successfully",
            "filename": filename,
            "file_size_bytes": file_size,
            "summary": summary
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


# ==========================================
# ENDPOINT 2: DATASET CLEANING
# ==========================================


@router.post("/clean")
def clean_uploaded_dataset(
    file: UploadFile = File(...),
    remove_duplicates: bool = Form(False),
    text_columns: str = Form(""),
    numeric_columns: str = Form(""),
    fill_numeric: bool = Form(False),
    fill_categorical: bool = Form(False),
    outlier_column: str = Form(""),
    outlier_method: Literal[
        "none", "cap", "trim", "winsor"
    ] = Form("none"),
    output_format: Literal[
        "json", "csv"
    ] = Form("json")
):

    dataframe, filename, _ = (
        read_uploaded_dataframe(file)
    )

    try:
        cleaned, report = clean_dataset(
            dataframe=dataframe,
            remove_duplicates=remove_duplicates,
            text_columns=parse_columns(text_columns),
            numeric_columns=parse_columns(numeric_columns),
            fill_numeric=fill_numeric,
            fill_categorical=fill_categorical,
            outlier_column=outlier_column.strip() or None,
            outlier_method=outlier_method
        )

        # Export cleaned dataset
        if output_format == "csv":

            csv_content = cleaned.to_csv(index=False)

            return Response(
                content=csv_content.encode("utf-8-sig"),
                media_type="text/csv",
                headers={
                    "Content-Disposition":
                        'attachment; filename="cleaned_dataset.csv"'
                }
            )

        # Generate JSON preview
        preview = json.loads(
            cleaned.head(20).to_json(
                orient="records",
                date_format="iso"
            )
        )

        return {
            "message": "Dataset cleaned successfully",
            "filename": filename,
            "cleaning_report": report,
            "preview": preview,
            "preview_rows": len(preview)
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


# ==========================================
# ENDPOINT 3: AUTOMATED EDA
# ==========================================


@router.post("/analyze")
def analyze_uploaded_dataset(
    file: UploadFile = File(...)
):

    dataframe, filename, _ = (
        read_uploaded_dataframe(file)
    )

    try:
        analysis = generate_eda(dataframe)

        return {
            "message": "EDA completed successfully",
            "filename": filename,
            "rows": len(dataframe),
            "columns": len(dataframe.columns),
            "analysis": analysis
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


# ==========================================
# ENDPOINT 4: GROUPBY ANALYSIS
# ==========================================


@router.post("/groupby")
def analyze_grouped_dataset(
    file: UploadFile = File(...),
    group_column: str = Form(...),
    numeric_column: str = Form(...)
):

    dataframe, _, _ = (
        read_uploaded_dataframe(file)
    )

    try:
        result = generate_grouped_analysis(
            dataframe,
            group_column,
            numeric_column
        )

        return {
            "message": "Grouped analysis completed",
            "group_column": group_column,
            "numeric_column": numeric_column,
            "results": json.loads(result)
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


# ==========================================
# ENDPOINT 5: SCATTER PLOT
# ==========================================


@router.post("/scatter")
def analyze_scatter_plot(
    file: UploadFile = File(...),
    x_column: str = Form(...),
    y_column: str = Form(...)
):

    dataframe, _, _ = (
        read_uploaded_dataframe(file)
    )

    try:
        result = generate_scatter_data(
            dataframe,
            x_column,
            y_column
        )

        return {
            "message": "Scatter data generated",
            "scatter": result
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )
