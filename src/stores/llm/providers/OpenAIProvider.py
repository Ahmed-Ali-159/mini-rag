from ..LLMInterface import LLMInterface
from openai import OpenAI
from groq import Groq
from ..LLMEnums import OpenAIEnums
import logging


class OpenAIProvider(LLMInterface):

    def __init__(self, api_key: str, api_url: str=None, 
                 default_input_max_characters: int=1000,
                 default_generation_max_output_tokens: int=1000,
                 default_generation_temperature: float=0.1):
        
        self.api_key = api_key
        self.api_url = api_url
        self.default_input_max_characters = default_input_max_characters
        self.default_generation_max_output_tokens = default_generation_max_output_tokens
        self.default_generation_temperature = default_generation_temperature

        self.generation_model_id = None

        self.embedding_model_id = None
        self.embedding_size = None

        # self.client = OpenAI(
        #     api_key = self.api_key,
        #     base_url = self.api_url
        # )
        self.client = OpenAI(
            api_key = self.api_key,
            base_url = self.api_url if self.api_url and len(self.api_url) else None
        )

        self.enums = OpenAIEnums
        self.logger = logging.getLogger(__name__)

    def set_generation_model(self, model_id: str):
        self.generation_model_id = model_id

    def set_embedding_model(self, model_id: str, embedding_size: int):
        self.embedding_model_id = model_id
        self.embedding_size = embedding_size


    def process_text(self, text:str):
        return text[:self.default_input_max_characters].strip()

    def generate_text(self, prompt: str, chat_history: list=[], max_output_tokens: int=None, temperature: float=None):

        if not self.client:
            self.logger.error("OpenAI client was not set")
            return None

        if not self.generation_model_id:
            self.logger.error("Generation model for OpenAI was not set")
            return None

        max_output_tokens = max_output_tokens if max_output_tokens else self.default_generation_max_output_tokens
        temperature = temperature if temperature else self.default_generation_temperature

        chat_history.append(
            self.construct_prompt(prompt=prompt, role=OpenAIEnums.USER.value)
        )

        # I guess now this is NOT the way we talk to OpenAI
        # response = self.client.chat.completions.create(
        #     model = self.generation_model_id,
        #     messages = chat_history,
        #     max_tokens = max_output_tokens,
        #     temperature = temperature
        # )
        response = self.client.responses.create(
            model = self.generation_model_id,
            input = chat_history,
            # max_tokens = max_output_tokens,
            # temperature = temperature
        )

        # if not response or not response.choices or len(response.choices) == 0 or not response.choices[0].message:
        #     self.logger.error("Error while generating text with OpenAI")
        #     return None

        # return response.choices[0].message["content"]
        # return response.choices[0].message.content
        return response.output_text

    
    def embed_text(self, text: str, document_type: str=None):
        if not self.client:
            self.logger.error("OpenAI client was not set")
            return None

        if not self.embedding_model_id:
            self.logger.error("Embedding model for OpenAI was not set")
            return None

        response = self.client.embeddings.create(
            model = self.embedding_model_id,
            input = text
        )

        if not response or not response.data or len(response.data) == 0 or not response.data[0].embedding:
            self.logger.error("Error while embedding text with OpenAI")
            return None

        return response.data[0].embedding

    def construct_prompt(self, prompt: str, role: str):
        return {
            "role": role,
            "content": self.process_text(prompt)
        }

# import logging
# from groq import Groq
# from ..LLMInterface import LLMInterface
# from ..LLMEnums import OpenAIEnums


# class OpenAIProvider(LLMInterface):

#     def __init__(
#         self,
#         api_key: str,
#         api_url: str = None,
#         default_input_max_characters: int = 1000,
#         default_generation_max_output_tokens: int = 1000,
#         default_generation_temperature: float = 0.1,
#     ):
#         self.api_key = api_key
#         # Strip /openai/v1 if present so Groq doesn't duplicate the path
#         cleaned_url = api_url.rstrip("/") if api_url else None
#         if cleaned_url and cleaned_url.endswith("/openai/v1"):
#             cleaned_url = cleaned_url[: -len("/openai/v1")] or None
#         self.api_url = cleaned_url

#         self.default_input_max_characters = default_input_max_characters
#         self.default_generation_max_output_tokens = default_generation_max_output_tokens
#         self.default_generation_temperature = default_generation_temperature

#         self.generation_model_id = None
#         self.embedding_model_id = None
#         self.embedding_size = None

#         self.client = Groq(
#             api_key=self.api_key,
#             base_url=self.api_url,
#         )

#         self.enums = OpenAIEnums
#         self.logger = logging.getLogger(__name__)

#     def set_generation_model(self, model_id: str):
#         self.generation_model_id = model_id

#     def set_embedding_model(self, model_id: str, embedding_size: int):
#         self.embedding_model_id = model_id
#         self.embedding_size = embedding_size

#     def process_text(self, text: str):
#         return text[: self.default_input_max_characters].strip()

#     def generate_text(
#         self,
#         prompt: str,
#         chat_history: list = None,
#         max_output_tokens: int = None,
#         temperature: float = None,
#     ):
#         if not self.client:
#             self.logger.error("Groq client was not set")
#             return None

#         if not self.generation_model_id:
#             self.logger.error("Generation model for Groq was not set")
#             return None

#         max_output_tokens = (
#             max_output_tokens
#             if max_output_tokens is not None
#             else self.default_generation_max_output_tokens
#         )
#         temperature = (
#             temperature
#             if temperature is not None
#             else self.default_generation_temperature
#         )

#         messages = list(chat_history) if chat_history else []
#         messages.append(
#             self.construct_prompt(prompt=prompt, role=self.enums.USER.value)
#         )

#         response = self.client.chat.completions.create(
#             model=self.generation_model_id,
#             messages=messages,
#             max_tokens=max_output_tokens,
#             temperature=temperature,
#         )

#         if not response or not response.choices or not response.choices[0].message:
#             self.logger.error("Error while generating text with Groq")
#             return None

#         return response.choices[0].message.content

#     def embed_text(self, text: str, document_type: str = None):
#         raise NotImplementedError(
#             "Groq client does not support embeddings; use CohereProvider for EMBEDDING_BACKEND."
#         )

#     def construct_prompt(self, prompt: str, role: str):
#         return {
#             "role": role,
#             "content": self.process_text(prompt),
#         }