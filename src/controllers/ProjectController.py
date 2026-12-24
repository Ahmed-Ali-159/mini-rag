import os

from .BaseController import BaseController # Import BaseController from the same package
from fastapi import UploadFile
from models import ResponseSignal

class ProjectController(BaseController):   # ProjectController inherits from BaseController
    def __init__(self):
        super().__init__()      # Call the constructor of the BaseController to initialize settings


    def get_project_path(self, project_id: str) -> str:
        """
        Get the directory path for a specific project.
        If the directory does not exist, it will be created.
        """
        project_dir = os.path.join(self.file_dir, str(project_id))
        
        # Create the directory if it doesn't exist
        if not os.path.exists(project_dir):
            os.makedirs(project_dir)
        
        return project_dir