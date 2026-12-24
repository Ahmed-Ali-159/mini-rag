from .BaseController import BaseController
from models.db_schemes import Project, DataChunk
from stores.llm.LLMEnums import DocumentTypeEnum
from typing import List
import json
import logging

class NLPController(BaseController):

    def __init__(self, vectordb_client, generation_client, embedding_client, template_parser):
        super().__init__()

        self.vectordb_client = vectordb_client
        self.generation_client = generation_client
        self.embedding_client = embedding_client
        self.template_parser = template_parser

        self.logger = logging.getLogger(__name__)

    def create_collection_name(self, project_id: str):
        return f"collection_{project_id}".strip()

    def reset_vector_db_collection(self, project: Project):
        collection_name = self.create_collection_name(project_id=project.project_id)
        return self.vectordb_client.delete_collection(collection_name = collection_name)

    def get_vector_db_collection_info(self, project: Project):
        collection_name = self.create_collection_name(project_id=project.project_id)
        collection_info = self.vectordb_client.get_collection_info(collection_name=collection_name)

        # return collection_info
        # return collection_info.model_dump() ---> it works
        return json.loads(
            json.dumps(collection_info, default=lambda x: x.__dict__)
        )

    def index_into_vector_db(self, project: Project, chunks: List[DataChunk], 
                             chunks_ids: List[int], do_reset: bool=False):

        # step 1: get collection name
        collection_name = self.create_collection_name(project_id=project.project_id)

        # step 2: manage items
        texts = [ c.chunk_text for c in chunks ]
        metadata = [ c.chunk_metadata for c in chunks ]

        vectors = [
            self.embedding_client.embed_text(text=text, document_type=DocumentTypeEnum.DOCUMENT.value)
            for text in texts
        ]

        if not vectors or any(v is None for v in vectors):
            return False

        # step 3: create collection in vector db if not exist
        _ = self.vectordb_client.create_collection(
            collection_name = collection_name, 
            embedding_size = self.embedding_client.embedding_size, 
            do_reset = do_reset
        )

        # step 4: insert into vector db
        is_inserted = self.vectordb_client.insert_many(
            collection_name=collection_name,
            texts = texts,
            metadata = metadata,
            vectors = vectors,
            record_ids = chunks_ids
        )

        return bool(is_inserted)

    # def search_vector_db_collection(self, project: Project, text: str, limit: int = 10):

    #     # Step 1: get collection name
    #     collection_name = self.create_collection_name(project_id=project.project_id)

    #     # Step 2: get text embedding vector
    #     vector = self.embedding_client.embed_text(text=text, 
    #                                              document_type = DocumentTypeEnum.QUERY.value)

    #     if not vector or len(vector) == 0:
    #         return False

    #     # Step 3: do semantic search
    #     results = self.vectordb_client.search_by_vector(
    #         collection_name=collection_name,
    #         vector=vector,
    #         limit=limit
    #     )

    #     if not results:
    #         return False

    #     return json.loads(
    #         json.dumps(results, default=lambda x: x.__dict__)
    #     )
        

    def search_vector_db_collection(self, project: Project, text: str, limit: int = 10):
        # Step 1: get collection name
        collection_name = self.create_collection_name(project_id=project.project_id)

        # Step 2: get text embedding vector
        vector = self.embedding_client.embed_text(
            text=text,
            document_type=DocumentTypeEnum.QUERY.value,
        )

        if not vector or len(vector) == 0:
            return None  # distinguish embedding failure from empty hits in routes/nlp.py

        # Step 3: do semantic search
        results = self.vectordb_client.search_by_vector(
            collection_name=collection_name,
            vector=vector,
            limit=limit,
        )

        if not results:
            return []

        # return [
        #     {
        #         "id": r.id,
        #         "score": r.score,
        #         "text": (r.payload or {}).get("text"),
        #         "metadata": (r.payload or {}).get("metadata"),
        #     }
        #     for r in results
        # ]
        return results

    def answer_rag_question(self, project: Project, query: str, limit: int = 10):

        answer, full_prompt, chat_history = None, None, None

        # Step 1: retrieve related documents
        retrieved_documents = self.search_vector_db_collection(
            project=project,
            text=query,
            limit=limit
        )

        if not retrieved_documents:
            self.logger.warning(f"No documents retrieved for project_id={project.project_id}")
            return None, None, None

        if not retrieved_documents or len(retrieved_documents) == 0:
            return answer, full_prompt, chat_history

        # Step 2: Construct LLM prompt
        system_prompt = self.template_parser.get("rag", "system_prompt")

        # documents_prompts = []
        # for idx, doc in enumerate(retrieved_documents):
        #     documents_prompts.append(
        #         self.template_parser.get("rag", "document_prompt", {
        #             "doc_num": idx + 1,
        #             "chunk_text": doc.text,
        #         })
        #     )

        documents_prompts = "\n".join([
            self.template_parser.get("rag", "document_prompt", {
                    "doc_num": idx + 1,
                    "chunk_text": self.generation_client.process_text(doc.text),
                })
            for idx, doc in enumerate(retrieved_documents)
        ])

        footer_prompt = self.template_parser.get("rag", "footer_prompt",{
            "query":query
        })

        chat_history = [
            self.generation_client.construct_prompt(
                prompt = system_prompt,
                role = self.generation_client.enums.SYSTEM.value,
            )
        ]

        full_prompt = "\n\n".join([documents_prompts, footer_prompt])

        answer = self.generation_client.generate_text(
            prompt = full_prompt,
            chat_history=chat_history
        )

        self.logger.info(
    f"RAG debug: docs={len(retrieved_documents)}, prompt_len={len(full_prompt or '')}, answer={answer!r}"
)
        
        return answer, full_prompt, chat_history