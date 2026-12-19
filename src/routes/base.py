from fastapi import FastAPI, APIRouter, Depends
import os
from helpers.config import get_settings, Settings


base_router = APIRouter(
    prefix="/api/v1",   # prefix for all routes in this router
    tags=["api_v1"]       # tag for all routes in this router
)  

# @base_router.get("/")   # base_router instead of app is used to define the route
# async def welcome_message():
#     app_name = os.getenv("APP_NAME")  # Get APP_NAME from environment variables
#     app_version = os.getenv("APP_VERSION")  # Get APP_VERSION from environment variables
#     return {
#         "app_name": app_name, 
#         "app_version": app_version
#         }

@base_router.get("/")   
async def welcome_message(app_settings: Settings = Depends(get_settings)):  # Use Depends to inject settings
    app_name = app_settings.APP_NAME  # Get APP_NAME from settings
    app_version = app_settings.APP_VERSION  # Get APP_VERSION from settings
    return {
        "app_name": app_name, 
        "app_version": app_version
        }