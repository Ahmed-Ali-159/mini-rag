from abc import ABC, abstractmethod

class LLMInterface(ABC):

    @abstractmethod
    def set_generation_model(self, model_id: str):
        pass

    @abstractmethod
    def set_embedding_model(self, model_id: str, embedding_size: int):
        pass

    @abstractmethod
    def generate_text(self, prompt: str, chat_history: list=[], max_output_tokens: int=None, temperature: float=None):
        pass

    @abstractmethod
    def embed_text(self, text: str, document_type: str=None):
        pass
    # why document_type is input ?!
        # document_type can matter because some embedding models generate different embeddings 
            # depending on whether the input is a search query or a document (paragraph).

    @abstractmethod
    def construct_prompt(self, prompt: str, role: str):
        pass



