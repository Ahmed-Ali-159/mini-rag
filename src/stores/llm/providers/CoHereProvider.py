# from ..LLMInterface import LLMInterface
# from ..LLMEnums import CoHereEnums, DocumentTypeEnum
# import cohere
# import logging


# class CoHereProvider(LLMInterface):
#     def __init__(self, api_key: str, 
#                      default_input_max_characters: int=1000,
#                      default_generation_max_output_tokens: int=1000,
#                      default_generation_temperature: float=0.1):
        
#         self.api_key = api_key
         
#         self.default_input_max_characters = default_input_max_characters
#         self.default_generation_max_output_tokens = default_generation_max_output_tokens
#         self.default_generation_temperature = default_generation_temperature

#         self.generation_model_id = None

#         self.embedding_model_id = None
#         self.embedding_size = None

#         self.client = cohere.Client(api_key = self.api_key)
#         # self.client = cohere.ClientV2(api_key="<YOUR API KEY>")

#         self.logger = logging.getLogger(__name__)


#     def set_generation_model(self, model_id: str):
#         self.generation_model_id = model_id

#     def set_embedding_model(self, model_id: str, embedding_size: int):
#         self.embedding_model_id = model_id
#         self.embedding_size = embedding_size

#     def process_text(self, text:str):
#         return text[:self.default_input_max_characters].strip()

#     def generate_text(self, prompt: str, chat_history: list=[], max_output_tokens: int=None, temperature: float=None):
        
#         if not self.client:
#             self.logger.error("Cohere client was not set")
#             return None

#         if not self.generation_model_id:
#             self.logger.error("Generation model for Cohere was not set")
#             return None

#         max_output_tokens = max_output_tokens if max_output_tokens else self.default_generation_max_output_tokens
#         temperature = temperature if temperature else self.default_generation_temperature


#         response = self.client.chat(
#             model = self.generation_model_id,
#             chat_history = chat_history,
#             message = self.process_text(prompt),
#             temperature = temperature,
#             max_tokens = max_output_tokens
#         )
#         # res = co.chat(
#         #     model="command-a-plus-05-2026",
#         #     messages=[
#         #         {"role": "system", "content": system_message},
#         #         {
#         #             "role": "user",
#         #             "content": "Write a title for a blog post about API design. Only output the title text.",
#         #         },
#         #         {"role": "assistant", "content": "Designing Perfect APIs"},
#         #         {
#         #             "role": "user",
#         #             "content": "Another one about generative AI.",
#         #         },
#         #     ],
#         # )


#         if not response or not response.text:
#             self.logger.error("Error while generating text with Cohere")
#             return None

#         return response.text    
#         # if not response or response.message.content[0].text:
#         #     self.logger.error("Error while generating text with Cohere")
#         #     return None

#         # return response.message.content[0].text


#     def embed_text(self, text: str, document_type: str=None):

#         if not self.client:
#             self.logger.error("Cohere client was not set")
#             return None

#         if not self.embedding_model_id:
#             self.logger.error("Embedding model for Cohere was not set")
#             return None

#         input_type = CoHereEnums.DOCUMENT.value
#         if document_type == DocumentTypeEnum.QUERY.value:
#             input_type = CoHereEnums.QUERY.value

#         response = self.client.embed(
#             model = self.embedding_model_id,
#             texts = [self.process_text(text)],
#             input_type = input_type,
#             embedding_types = ["float"]
#         )
#         # res = co.embed(
#         #         texts=phrases,
#         #         model=model,
#         #         input_type=input_type,
#         #         output_dimension=1024,    ----> we should send the output_dimension
#         #         embedding_types=["float"],
#         #     )

#         if not response or not response.embeddings or not response.embeddings.float:
#             self.logger.error("Error while embedding text with CoHere")
#             return None

#         return response.embeddings.float[0]


#     def construct_prompt(self, prompt: str, role: str):
#         return {
#             "role": role,
#             "text": self.process_text(prompt)
#         }
#     # def construct_prompt(self, prompt: str, role: str):
#     #     return {
#     #         "role": role,
#     #         "content": self.process_text(prompt)
#     #     }

import logging
import time
import cohere
import httpx
from ..LLMInterface import LLMInterface
from ..LLMEnums import CoHereEnums, DocumentTypeEnum


class CoHereProvider(LLMInterface):
    def __init__(
        self,
        api_key: str,
        default_input_max_characters: int = 1000,
        default_generation_max_output_tokens: int = 1000,
        default_generation_temperature: float = 0.1,
        timeout: float = 60.0,
        max_retries: int = 3,
    ):
        self.api_key = api_key
        self.default_input_max_characters = default_input_max_characters
        self.default_generation_max_output_tokens = default_generation_max_output_tokens
        self.default_generation_temperature = default_generation_temperature
        self.max_retries = max_retries

        self.generation_model_id = None
        self.embedding_model_id = None
        self.embedding_size = None

        http_client = httpx.Client(timeout=timeout)
        self.client = cohere.Client(api_key=self.api_key, httpx_client=http_client)

        self.enums = CoHereEnums
        self.logger = logging.getLogger(__name__)

    def set_generation_model(self, model_id: str):
        self.generation_model_id = model_id

    def set_embedding_model(self, model_id: str, embedding_size: int):
        self.embedding_model_id = model_id
        self.embedding_size = embedding_size

    def process_text(self, text: str):
        return text[: self.default_input_max_characters].strip()

    def _call_with_retry(self, fn, label: str):
        last_exc = None
        for attempt in range(self.max_retries):
            try:
                return fn()
            except (httpx.TimeoutException, TimeoutError, OSError) as exc:
                last_exc = exc
                if attempt == self.max_retries - 1:
                    break
                sleep_s = 0.5 * (2 ** attempt)
                self.logger.warning(
                    "%s transient error (attempt %d/%d): %s; retrying in %.1fs",
                    label,
                    attempt + 1,
                    self.max_retries,
                    exc,
                    sleep_s,
                )
                time.sleep(sleep_s)
        self.logger.error("%s failed after %d attempts: %s", label, self.max_retries, last_exc)
        return None

    def generate_text(
        self,
        prompt: str,
        chat_history: list = [],
        max_output_tokens: int = None,
        temperature: float = None,
    ):
        if not self.client:
            self.logger.error("Cohere client was not set")
            return None

        if not self.generation_model_id:
            self.logger.error("Generation model for Cohere was not set")
            return None

        max_output_tokens = max_output_tokens or self.default_generation_max_output_tokens
        temperature = temperature if temperature is not None else self.default_generation_temperature
        processed_prompt = self.process_text(prompt)

        response = self._call_with_retry(
            lambda: self.client.chat(
                model=self.generation_model_id,
                chat_history=chat_history,
                message=processed_prompt,
                temperature=temperature,
                max_tokens=max_output_tokens,
            ),
            "Cohere chat",
        )

        if not response or not response.text:
            self.logger.error("Error while generating text with Cohere")
            return None

        return response.text

    def embed_text(self, text: str, document_type: str = None):
        if not self.client:
            self.logger.error("Cohere client was not set")
            return None

        if not self.embedding_model_id:
            self.logger.error("Embedding model for Cohere was not set")
            return None

        input_type = CoHereEnums.DOCUMENT.value
        if document_type == DocumentTypeEnum.QUERY.value:
            input_type = CoHereEnums.QUERY.value

        processed_text = [self.process_text(text)]

        response = self._call_with_retry(
            lambda: self.client.embed(
                model=self.embedding_model_id,
                texts=processed_text,
                input_type=input_type,
                embedding_types=["float"],
            ),
            "Cohere embed",
        )

        if not response or not response.embeddings or not response.embeddings.float:
            self.logger.error("Error while embedding text with CoHere")
            return None

        return response.embeddings.float[0]

    def construct_prompt(self, prompt: str, role: str):
        return {
            "role": role,
            "text": self.process_text(prompt),
        }