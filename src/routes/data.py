from fastapi import FastAPI, APIRouter, Depends, UploadFile, status
from fastapi.responses import JSONResponse
import os
from helpers.config import get_settings, Settings
from controllers import DataController, ProjectController, ProcessController
import aiofiles
from models import ResponseSignal
from .schemes.data import ProcessRequest

import logging


logger = logging.getLogger("uvicorn.error")  # Use uvicorn's logger for logging errors

data_router = APIRouter(
    prefix="/api/v1/data",   # prefix for all routes in this router
    tags=["api_v1", "data"]       # tag for all routes in this router
)  

# This endpoint will take a file and store it in the local storage
# it will take the project id to put the file in the correct folder to apply the concept of multi-tenancy
@data_router.post("/upload/{project_id}")
async def upload_data(project_id: str, file: UploadFile, 
                      app_settings: Settings = Depends(get_settings)):   

    # Validate file properties
    data_controller = DataController()
    is_valid, result_signal = data_controller.validate_uploaded_file(file=file)

    if not is_valid:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"signal": result_signal}
        )

    # Get the project directory path using function get_project_path from ProjectController 
    project_dir_path = ProjectController().get_project_path(project_id=project_id)

    # Define the path to save the uploaded file
    file_path, file_id = data_controller.generate_unique_filepath(
        orig_file_name=file.filename, project_id=project_id
        )

    # Save the uploaded file to the specified path and writing it in chunks to avoid memory issues
    try:
        async with aiofiles.open(file_path, 'wb') as f:
            while chunk := await file.read(app_settings.FILE_DEFAULT_CHUNK_SIZE):
                await f.write(chunk)
    except Exception as e:
        
        logger.error(f"Error saving file: {e}")
        
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"signal": ResponseSignal.FILE_UPLOAD_FAILED.value}
        )

    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content={
            "signal": ResponseSignal.FILE_UPLOAD_SUCCESS.value,
            "file_id": file_id
        }
    )


@data_router.post("/process/{project_id}")
async def process_endpoint(project_id: str, process_request: ProcessRequest):
    """
    Endpoint to process the uploaded file based on the provided parameters.
    This endpoint will handle the processing of the file, including splitting it into chunks.
    """
    file_id = process_request.file_id  # Extract the file ID from the request
    chunk_size = process_request.chunk_size  # Extract the chunk size from the request
    overlap_size = process_request.overlap_size  # Extract the overlap size from the request
    
    process_controller = ProcessController(project_id=project_id)


    # Get the content of the uploaded file
    file_content = process_controller.get_file_content(file_id=file_id)

    # Process the content of the uploaded file by splitting it into chunks
    file_chunks = process_controller.process_file_content(
            file_content=file_content,
            file_id=file_id,
            chunk_size=chunk_size,
            overlap_size=overlap_size
        )

    if file_chunks is None or len(file_chunks) == 0:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                "signal": ResponseSignal.PROCESSING_FAILED.value
                }
        )

    return file_chunks  # Return the processed file chunks as the response
    
    # return JSONResponse(
    #         status_code=status.HTTP_200_OK,
    #         content={
    #             "signal": ResponseSignal.PROCESSING_SUCCESS.value,
    #             "chunks": file_chunks
    #         }
    #     )


