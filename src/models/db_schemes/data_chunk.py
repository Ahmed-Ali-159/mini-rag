# from pydantic import BaseModel, Field
# from typing import Optional
# from bson.objectid import ObjectId

# class DataChunk(BaseModel):
#     _id: Optional[ObjectId] = Field(None, alias="_id", description="MongoDB ObjectId for the data chunk")
#     chunk_text: str = Field(..., min_length=1, description="Text content of the chunk")
#     chunk_metadata: dict = Field(..., description="Metadata associated with the chunk")
#     chunk_order: int = Field(..., gt=0, description="Order of the chunk in the sequence of chunks")
#     chunk_project_id: ObjectId

#     file_id: str = Field(..., description="Identifier for the file this chunk belongs to")


#     class Config:
#         arbitrary_types_allowed = True  # Allow arbitrary types (like ObjectId)

from typing import Optional
from bson.objectid import ObjectId
from pydantic import BaseModel, ConfigDict, Field


class DataChunk(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
        arbitrary_types_allowed=True,
    )

    id: Optional[ObjectId] = Field(
        default=None,
        alias="_id",
        description="MongoDB ObjectId for the data chunk",
    )
    chunk_text: str = Field(..., min_length=1, description="Text content of the chunk")
    chunk_metadata: dict 
    chunk_order: int = Field(..., gt=0, description="Order of the chunk in the sequence of chunks")
    chunk_project_id: ObjectId
    chunk_asset_id: ObjectId

    @classmethod
    def get_indexes(cls):
        return [
            {
                "key":[
                    ("chunk_project_id", 1)
                    ],
                "name": "chunk_project_id_index_1",
                "unique": False
            }
        ]    

class RetrievedDocument(BaseModel):
    text: str
    score: float