# from pydantic import BaseModel, Field, validator
# from typing import Optional
# from bson.objectid import ObjectId

# class Project(BaseModel):
#     _id: Optional[ObjectId] = Field(None, alias="_id", description="MongoDB ObjectId for the project")
#     project_id: str = Field(..., min_length=1, description="Unique identifier for the project")


#     @validator("project_id")
#     def validate_project_id(cls, value):    # cls is the class itself, value is the value of the field being validated
#         """
#         Validates the project_id field.
#         """
#         if not value.isalnum():  # Check if the project_id is alphanumeric
#             raise ValueError("project_id must be alphanumeric")  # Raise an error if not
#         return value

#     class Config:
#         arbitrary_types_allowed = True          # Allow arbitrary types (like ObjectId)


from typing import Optional
from bson.objectid import ObjectId
from pydantic import BaseModel, ConfigDict, Field, field_validator


class Project(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
        arbitrary_types_allowed=True,
    )

    id: Optional[ObjectId] = Field(
        default=None,
        alias="_id",
        description="MongoDB ObjectId for the project",
    )
    project_id: str = Field(
        ...,
        min_length=1,
        description="Unique identifier for the project",
    )

    @field_validator("project_id")
    @classmethod
    def validate_project_id(cls, value: str) -> str:
        """Validates the project_id field."""
        if not value.isalnum():
            raise ValueError("project_id must be alphanumeric")
        return value

    @classmethod
    def get_indexes(cls):
        return [
            {
                "key":[
                    ("project_id", 1)
                    ],
                "name":"prject_id_index_1",
                "unique":True
            }
        ]