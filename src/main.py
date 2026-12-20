from fastapi import FastAPI
from routes import base, data
from motor.motor_asyncio import AsyncIOMotorClient
from helpers.config import get_settings


app = FastAPI()     # make an instance of FastAPI class

@app.on_event("startup")
async def startup_db_client():
    """
    Event handler for application startup.
    Initializes the MongoDB client and attaches it to the FastAPI app instance.
    """
    settings = get_settings()  # Load settings from config
    app.mongodb_conn = AsyncIOMotorClient(settings.MONGODB_URL)  # Initialize MongoDB client
    app.db_client = app.mongodb_conn[settings.MONGODB_DATABASE]  # Access the specified database


@app.on_event("shutdown")
async def shutdown_db_client():
    """
    Event handler for application shutdown.
    Closes the MongoDB client connection.
    """
    app.mongodb_conn.close()  # Close the MongoDB client connection


app.include_router(base.base_router)  # include the base router in the FastAPI app
app.include_router(data.data_router)  # include the data router in the FastAPI app

