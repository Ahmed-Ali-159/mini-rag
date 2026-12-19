from fastapi import FastAPI

from routes import base, data

app = FastAPI()     # make an instance of FastAPI class

app.include_router(base.base_router)  # include the base router in the FastAPI app
app.include_router(data.data_router)  # include the data router in the FastAPI app

