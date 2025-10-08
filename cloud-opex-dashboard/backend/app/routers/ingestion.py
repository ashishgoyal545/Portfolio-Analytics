from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List
import pandas as pd
import os
import shutil

from ...database import get_db
from ...etl.normalizer import normalize_and_store_data

router = APIRouter()

UPLOAD_DIR = "data/inbox" # This should be mounted as a volume in Docker

@router.post("/upload", summary="Upload multi-cloud cost export CSV")
async def upload_cost_data(
    provider: str,
    file: UploadFile = File(...),
    background_tasks: BackgroundTasks = BackgroundTasks(),
    db: Session = Depends(get_db)
):
    """
    Uploads a multi-cloud cost export CSV file for a specified provider.
    The file will be processed in the background.
    """
    if provider not in ["aws", "azure", "gcp"]:
        raise HTTPException(status_code=400, detail="Invalid provider. Must be 'aws', 'azure', or 'gcp'.")

    os.makedirs(UPLOAD_DIR, exist_ok=True)
    file_location = os.path.join(UPLOAD_DIR, file.filename)

    try:
        with open(file_location, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Could not save file: {e}")

    # Add background task to process the file
    background_tasks.add_task(normalize_and_store_data, file_location, provider, db)

    return {"message": f"File '{file.filename}' uploaded and scheduled for processing for provider '{provider}'."}

@router.post("/scan", summary="Scan inbox directory for new CSVs")
async def scan_inbox_for_csvs(
    background_tasks: BackgroundTasks = BackgroundTasks(),
    db: Session = Depends(get_db)
):
    """
    Scans the pre-configured inbox directory for new CSV files and processes them.
    Assumes file names or a manifest indicate the provider.
    For simplicity, we'll assume files are named like 'aws_cost.csv', 'azure_cost.csv', 'gcp_cost.csv'.
    """
    processed_files = []
    for filename in os.listdir(UPLOAD_DIR):
        if filename.endswith(".csv"):
            file_path = os.path.join(UPLOAD_DIR, filename)
            provider = None
            if "aws" in filename.lower():
                provider = "aws"
            elif "azure" in filename.lower():
                provider = "azure"
            elif "gcp" in filename.lower():
                provider = "gcp"

            if provider:
                background_tasks.add_task(normalize_and_store_data, file_path, provider, db)
                processed_files.append(filename)
            else:
                print(f"Warning: Could not determine provider for file {filename}. Skipping.")

    if not processed_files:
        return {"message": "No new CSV files found or processed in the inbox directory."}

    return {"message": f"Scheduled processing for files: {', '.join(processed_files)}."}
