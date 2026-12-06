from pathlib import Path

from fastapi import APIRouter, UploadFile, File, HTTPException
from services.dataset_service import read_dataset, generate_summary


router = APIRouter(
    prefix="/datasets",
    tags=["Datasets"]
)


# Maximum file size: 10 MB
MAX_FILE_SIZE = 10 * 1024 * 1024

ALLOWED_EXTENSIONS = {".csv", ".xlsx"}


@router.post("/upload")
def upload_dataset(file: UploadFile = File(...)):

    try:
        filename = file.filename or ""
        extension = Path(filename).suffix.lower()

        # Validate file format
        if extension not in ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=400,
                detail="Only CSV and XLSX files are allowed"
            )

        # Read file with a size limit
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

        # Process dataset
        dataframe = read_dataset(content, filename)

        summary = generate_summary(dataframe)

        return {
            "message": "Dataset uploaded successfully",
            "filename": filename,
            "file_size_bytes": len(content),
            "summary": summary
        }

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Unable to process the dataset"
        )

    finally:
        file.file.close()
