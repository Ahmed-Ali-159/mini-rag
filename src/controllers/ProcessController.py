from .BaseController import BaseController
from .ProjectController import ProjectController
import os
from langchain_community.document_loaders import TextLoader, PyMuPDFLoader
from models import ProcessingEnum
from langchain_text_splitters import RecursiveCharacterTextSplitter

class ProcessController(BaseController):
    def __init__(self, project_id: str):
        super().__init__()  # Call the constructor of the BaseController to initialize settings
        self.project_id = project_id  # Store the project ID for use in processing
        self.project_path = ProjectController().get_project_path(project_id=project_id)  # Get the project path using ProjectController 


    def get_file_extension(self, file_id: str) -> str:
        """
        Get the file extension of the uploaded file based on its ID.
        This is useful for determining how to process the file based on its type.
        """
        return os.path.splitext(file_id)[-1]  # Get the file extension from the file ID (e.g., '.txt', '.pdf', etc.)

    def get_file_loader(self, file_id: str):
        """
        Get the appropriate file loader based on the file extension.
        This allows for different processing strategies based on file type.
        """
        file_extension = self.get_file_extension(file_id=file_id)  # Get the file extension
        file_path = os.path.join(self.project_path, file_id)  # Construct the full path to the file

        if not os.path.exists(file_path):
            return None

        if file_extension == ProcessingEnum.TEXT.value:
            return TextLoader(file_path, encoding="utf-8")  # Use TextLoader for .txt files
        elif file_extension == ProcessingEnum.PDF.value:
            return PyMuPDFLoader(file_path)  # Use PyMuPDFLoader for .pdf files
        else:
            raise ValueError(f"Unsupported file type: {file_extension}")  # Raise an error for unsupported file types

    def get_file_content(self, file_id: str):
        """
        Get the content of the uploaded file using the appropriate loader.
        This method abstracts away the details of how to load different file types.
        """
        loader = self.get_file_loader(file_id=file_id)  # Get the appropriate loader for the file
        if loader:    
            return loader.load()  # Load and return the content of the file
                              # .load() returns a list of Document objects, each containing the content and metadata of the file 
        return None

    def process_file_content(self, file_content: list, file_id: str, chunk_size: int = 100, overlap_size: int = 20):
        """
        Process the content of the uploaded file by splitting it into chunks.
        This is useful for downstream processing tasks that require smaller segments of text.
        """
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,  # Size of each chunk
            chunk_overlap=overlap_size,  # Overlap between chunks
            length_function=len  # Function to determine the length of each chunk
        )

        file_content_texts = [
            doc.page_content 
            for doc in file_content  # Extract the text content from each Document object
        ]

        file_content_metadata = [
            doc.metadata 
            for doc in file_content  # Extract the metadata from each Document object
        ]

        chunks = text_splitter.create_documents(
            texts=file_content_texts,  # List of text content to be split into chunks
            metadatas=file_content_metadata  # Corresponding metadata for each chunk
        )

        return chunks  # Return the processed chunks