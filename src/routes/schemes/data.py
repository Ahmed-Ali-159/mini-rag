from pydantic import BaseModel
from typing import Optional

class ProcessRequest(BaseModel):
    file_id: str = None
    chunk_size: Optional[int] = 100  # Default chunk size for processing, can be overridden by the user
    overlap_size: Optional[int] = 20  # Default overlap size for processing, can be overridden by the user
    do_reset: Optional[int] = 0     # Flag to indicate whether to reset the processing state

