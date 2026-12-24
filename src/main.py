from fastapi import FastAPI
from routes import base, data, nlp
# from motor.motor_asyncio import AsyncIOMotorClient
from helpers.config import get_settings
from stores.llm.LLMProviderFactory import LLMProviderFactory
from stores.vectordb.VectorDBProviderFactory import VectorDBProviderFactory
from stores.llm.templates.template_parser import TemplateParser
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker


app = FastAPI()     # make an instance of FastAPI class

@app.on_event("startup")
async def startup_span():
    """
    Event handler for application startup.
    Initializes the MongoDB client and attaches it to the FastAPI app instance.
    """
    settings = get_settings()  # Load settings from config

    # app.mongodb_conn = AsyncIOMotorClient(settings.MONGODB_URL)  # Initialize MongoDB client
    # app.db_client = app.mongodb_conn[settings.MONGODB_DATABASE]  # Access the specified database

    # postgres_conn = f"posgresql+asyncpg://user:pass@localhost:5432/database_name" 
    postgres_conn = f"postgresql+asyncpg://{settings.POSTGRES_USERNAME}:{settings.POSTGRES_PASSWORD}@{settings.POSTGRES_HOST}:{settings.POSTGRES_PORT}/{settings.POSTGRES_MAIN_DATABASE}"
    app.db_engine = create_async_engine(postgres_conn)
    app.db_client = sessionmaker(
        app.db_engine, class_=AsyncSession, expire_on_commit=False
    )


    llm_provider_factory = LLMProviderFactory(settings)
    vectordb_provider_factory = VectorDBProviderFactory(settings)

    # Generation Client
    app.generation_client = llm_provider_factory.create(provider = settings.GENERATION_BACKEND)
    app.generation_client.set_generation_model(model_id=settings.GENERATION_MODEL_ID)

    # Embedding Client
    app.embedding_client = llm_provider_factory.create(provider = settings.EMBEDDING_BACKEND)
    app.embedding_client.set_embedding_model(model_id = settings.EMBEDDING_MODEL_ID, 
                                             embedding_size = settings.EMBEDDING_MODEL_SIZE)

    # VectorDB Client
    app.vectordb_client = vectordb_provider_factory.create(
        provider = settings.VECTOR_DB_BACKEND
    )
    app.vectordb_client.connect()

    app.template_parser = TemplateParser(
        language=settings.PRIMARY_LANG,
        default_language=settings.DEFAULT_LANG,

    )


@app.on_event("shutdown")
async def shutdown_span():
    """
    Event handler for application shutdown.
    Closes the MongoDB client connection.
    """
    # app.mongodb_conn.close()  # Close the MongoDB client connection
    app.db_engine.dispose()
    app.vectordb_client.disconnect()


app.include_router(base.base_router)  # include the base router in the FastAPI app
app.include_router(data.data_router)  # include the data router in the FastAPI app
app.include_router(nlp.nlp_router)

