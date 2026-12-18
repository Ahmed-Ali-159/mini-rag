from fastapi import FastAPI
app = FastAPI()     # make an instance of FastAPI class


@app.get("/welcome")  # decorator to define the route for the root endpoint
def welcome_message():
    return {"message": "Welcome to mini-rag API!"}