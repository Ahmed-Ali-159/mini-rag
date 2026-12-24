from fastapi import FastAPI, APIRouter, Depends, UploadFile, status, Request
from fastapi.responses import JSONResponse
import os
from helpers.config import get_settings, Settings
from controllers import DataController, ProjectController, ProcessController
import aiofiles
from models import ResponseSignal
from .schemes.data import ProcessRequest
from models.ProjectModel import ProjectModel
from models.ChunkModel import ChunkModel
from models.AssetModel import AssetModel
from models.db_schemes import DataChunk, Asset
from models.enums.AssetTypeEnum import AssetTypeEnum

import logging


logger = logging.getLogger("uvicorn.error")  # Use uvicorn's logger for logging errors

data_router = APIRouter(
    prefix="/api/v1/data",   # prefix for all routes in this router
    tags=["api_v1", "data"]       # tag for all routes in this router
)  

# This endpoint will take a file and store it in the local storage
# it will take the project id to put the file in the correct folder to apply the concept of multi-tenancy
@data_router.post("/upload/{project_id}")
async def upload_data(request: Request, project_id: int, file: UploadFile, 
                      app_settings: Settings = Depends(get_settings)):   

    project_model = await ProjectModel.create_instance(
        db_client=request.app.db_client
    )

    project = await project_model.get_project_or_create_one(project_id=project_id)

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

    # store the assets into the database
    asset_model = await AssetModel.create_instance(
        db_client = request.app.db_client
    )

    asset_resource = Asset(
        asset_project_id=project.project_id,
        asset_type=AssetTypeEnum.FILE.value,
        asset_name=file_id,
        asset_size=os.path.getsize(file_path)
    )

    asset_record = await asset_model.create_asset(asset=asset_resource)

    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content={
            "signal": ResponseSignal.FILE_UPLOAD_SUCCESS.value,
            "file_id": str(asset_record.asset_id),
        }
    )


@data_router.post("/process/{project_id}")
async def process_endpoint(request: Request, project_id: int, process_request: ProcessRequest):
    """
    Endpoint to process the uploaded file based on the provided parameters.
    This endpoint will handle the processing of the file, including splitting it into chunks.
    """
    # file_id = process_request.file_id  # Extract the file ID from the request
    chunk_size = process_request.chunk_size  # Extract the chunk size from the request
    overlap_size = process_request.overlap_size  # Extract the overlap size from the request
    do_reset = process_request.do_reset

    project_model = await ProjectModel.create_instance(
        db_client=request.app.db_client
    )

    project = await project_model.get_project_or_create_one(project_id=project_id)

    asset_model = await AssetModel.create_instance(
            db_client = request.app.db_client
            )

    project_file_ids = {}

    if process_request.file_id:
        asset_record = await asset_model.get_asset_record(
            asset_project_id=project.project_id,
            asset_name=process_request.file_id
        )

        if asset_record is None:
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={
                        "signal": ResponseSignal.FILE_ID_ERROR.value,
                            },
                    )

        project_file_ids = {
            asset_record.asset_: asset_record.asset_name
        }

    else:
                
        project_files = await asset_model.get_all_project_assets(
            asset_project_id=project.project_id, 
            asset_type=AssetTypeEnum.FILE.value
        )

        project_file_ids = {
            record.asset_id: record.asset_name
            for record in project_files
        }
            

    if len(project_file_ids) == 0:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                "signal": ResponseSignal.NO_FILES_ERROR.value,
                "inserted_chunks": no_records,
                },
            )
    
    process_controller = ProcessController(project_id=project_id)

    no_records = 0
    no_files = 0

    chunk_model = await ChunkModel.create_instance(
        db_client=request.app.db_client
        )

    if do_reset == 1:
        _ = await chunk_model.delete_chunk_by_project_id(project_id=project.project_id)

    for asset_id, file_id in project_file_ids.items():
        # Get the content of the uploaded file
        file_content = process_controller.get_file_content(file_id=file_id)

        if file_content is None:
            logger.error(f"Error while processing file: {file_id}")
            continue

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

        file_chunks_records = [
            DataChunk(
                chunk_text=chunk.page_content,
                chunk_metadata=chunk.metadata,
                chunk_order=i+1,
                chunk_project_id=project.project_id,
                chunk_asset_id=asset_id
            )
            for i, chunk in enumerate(file_chunks)
        ]

        no_records += await chunk_model.insert_many_chunks(chunks=file_chunks_records)
        no_files += 1

    return JSONResponse(
    status_code=status.HTTP_200_OK,
    content={
        "signal": ResponseSignal.PROCESSING_SUCCESS.value,
        "inserted_chunks": no_records,
        "processed_files":no_files,
        },
    )


    
