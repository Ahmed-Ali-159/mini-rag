from fastapi import FastAPI
from dotenv import load_dotenv
load_dotenv()  # Load environment variables from .env file

from routes import base

app = FastAPI()     # make an instance of FastAPI class

app.include_router(base.base_router)  # include the base router in the FastAPI app

