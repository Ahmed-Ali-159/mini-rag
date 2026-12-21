import os
from helpers.config import get_settings, Settings
import random
import string

class BaseController:
    def __init__(self):
        
        self.app_settings: Settings = get_settings()  # Load settings from config
        self.base_dir = os.path.dirname(os.path.dirname(__file__))  # Get the base directory of the project ---> path of src folder
        self.file_dir = os.path.join(self.base_dir, "assets/files")  # Define the path to the 'files' directory

        self.database_dir = os.path.join(self.base_dir, "assets/database")

    # Generate a unique filename based on the original filename and project ID
    def generate_random_string(self, length: int = 12) -> str:
        """
        Generate a random string of specified length.
        This can be used for creating unique identifiers or filenames.
        """
        letters = string.ascii_letters + string.digits  # Include both letters and digits
        return ''.join(random.choice(letters) for _ in range(length))  # Generate the random string

    def get_database_path(self, db_name: str):
        database_path = os.path.join(
            self.database_dir, db_name
        )

        if not os.path.exists(database_path):
            os.makedirs(database_path)

        return database_path