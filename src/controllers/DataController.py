from .BaseController import BaseController # Import BaseController from the same package
from fastapi import UploadFile
from models import ResponseSignal
from .ProjectController import ProjectController
import re
import os



class DataController(BaseController):   # DataController inherits from BaseController
    def __init__(self):
        super().__init__()      # Call the constructor of the BaseController to initialize settings

    def validate_uploaded_file(self, file: UploadFile) -> bool:
        """
        Validate the uploaded file based on its type and size.
        Returns True if valid, False otherwise.
        """
        # Check if the file type is allowed
        if file.content_type not in self.app_settings.FILE_ALLOWED_TYPES:
            return False, ResponseSignal.FILE_TYPE_NOT_SUPPORTED.value

        # Check if the file size exceeds the maximum allowed size
        max_size_bytes = self.app_settings.FILE_MAX_SIZE_MB * 1024 * 1024  # Convert MB to bytes
        if file.size > max_size_bytes:
            return False, ResponseSignal.FILE_SIZE_EXCEEDED.value

        return True, ResponseSignal.FILE_VALIDATED_SUCCESS.value

    def generate_unique_filepath(self, orig_file_name: str, project_id: str) -> str:
        """
        Generate a unique file path by appending a random string to the original filename.
        This helps in avoiding filename collisions when multiple files are uploaded.
        The main purpose of this function is to ensure that each uploaded file has a unique path, even if multiple files with the same original name are uploaded to the same project.
        """

        random_key = self.generate_random_string()  # Generate a random string for uniqueness
        project_path = ProjectController().get_project_path(project_id=project_id)  # Get the project path using ProjectController

        # Clean the original filename to remove unwanted characters
        cleaned_file_name = self.get_clean_file_name(orig_file_name)

        new_file_path = os.path.join(project_path, random_key + "_" + cleaned_file_name)  # Create the new file path

        while os.path.exists(new_file_path):  # Check if the file already exists
            random_key = self.generate_random_string()  # Generate a new random string
            new_file_path = os.path.join(project_path, random_key + "_" + cleaned_file_name)  # Create a new file path

        return new_file_path, random_key + "_" + cleaned_file_name  # Return the unique file path and the random key

    def get_clean_file_name(self, orig_file_name: str) -> str:
        """
        Clean the filename by removing any unwanted characters.
        This can help in avoiding issues with file paths and names.
        """
        # remove any special characters, except underscore and .
        cleaned_file_name = re.sub(r'[^a-zA-Z0-9_.]', '', orig_file_name.strip())

        # replace spaces with underscores
        cleaned_file_name = cleaned_file_name.replace(' ', '_')

        return cleaned_file_name