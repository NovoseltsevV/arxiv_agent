from typing import Sequence
from langchain_chroma import Chroma
from concoction import Configuration
from langchain_core.documents import Document
from pydantic import BaseModel
from langchain_core.embeddings import Embeddings
from langchain_huggingface import HuggingFaceEmbeddings
from rag_service.storage.abstract_vector_store import VectorStore
import torch


@Configuration("app.chroma_config")
class ChromaVectorStoreConfig(BaseModel):
    base_dir: str
    child_store_name: str
    parent_store_name: str
    embedding_model_path: str
    embedding_model_kwargs: dict


class DummyParentEmbeddings(Embeddings):
    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [[0.0] * 384 for _ in texts]

    def embed_query(self, text: str) -> list[float]:
        return [0.0] * 384


class ChromaVectorStore(VectorStore):
    def __init__(
        self,
        config: ChromaVectorStoreConfig
    ):
        self.config = config
        self.embeddings = self.setup_embedding_model()
        self.dummy_parent_embeddings = DummyParentEmbeddings()
        self.child_chunks_db = Chroma(
            collection_name=self.config.child_store_name,
            embedding_function=self.embeddings,
            persist_directory=self.config.base_dir
        )
        self.parent_chunks_db = Chroma(
            collection_name=self.config.parent_store_name,
            embedding_function=self.dummy_parent_embeddings,
            persist_directory=self.config.base_dir
        )

    def setup_embedding_model(
        self
    ) -> Embeddings:
        if torch.backends.mps.is_available():
            device = "mps"
        else:
            device = "cpu"

        model_kwargs = {
            "device": device,
            "local_files_only": True
        }
        embeddings = HuggingFaceEmbeddings(
            model_name=self.config.embedding_model_path,
            model_kwargs=model_kwargs,
            encode_kwargs=self.config.embedding_model_kwargs
        )
        return embeddings

    def _get_appropriate_db(self, chunk_type: str) -> Chroma:
        if chunk_type == "child":
            chroma_db = self.child_chunks_db
        elif chunk_type == "parent":
            chroma_db = self.parent_chunks_db
        else:
            raise ValueError(
                f"Ошибка: не реализована логика работы с чанками типа {chunk_type}"
            )
        return chroma_db

    async def aadd_documents(
        self,
        documents: list[Document],
        chunk_type: str
    ) -> list[str]:
        chroma_db = self._get_appropriate_db(chunk_type)
        doc_ids = [doc.metadata["_id"] for doc in documents]
        return await chroma_db.aadd_documents(documents, ids=doc_ids)

    async def adelete(
        self,
        ids: list[str] | None,
        chunk_type: str,
        **kwargs
    ) -> bool | None:
        chroma_db = self._get_appropriate_db(chunk_type)
        return await chroma_db.adelete(ids, **kwargs)

    async def asimilarity_search_with_score(
        self,
        query: str,
        k: int,
        filter: dict | None
    ) -> list[tuple[Document, float]]:
        """Функция для поиска среди маленьких чанков"""
        search_results = await self.child_chunks_db.asimilarity_search_with_score(
            query=query,
            k=k,
            filter=filter
        )
        return [
            (doc, 1 - distance)
            for doc, distance in search_results
        ]

    async def aget_by_ids(
        self,
        ids: Sequence[str],
        chunk_type: str
    ) -> list[Document]:
        chroma_db = self._get_appropriate_db(chunk_type)
        return await chroma_db.aget_by_ids(ids)

    async def aget_parent_chunks(
        self,
        small_chunks_info: list[tuple[Document, float]]
    ) -> list[Document]:
        unique_parents_ids = []
        unique_parents_score = {}
        sorted_info = sorted(
            small_chunks_info,
            key=lambda x: -x[1]
        )
        for chunk, score in sorted_info:
            parent_id = chunk.metadata["parent_id"]
            if parent_id not in unique_parents_ids:
                unique_parents_ids.append(parent_id)
                unique_parents_score[parent_id] = score
        parents =  await self.aget_by_ids(
            ids=unique_parents_ids,
            chunk_type="parent"
        )
        for parent in parents:
            parent.metadata["similarity_score"] = unique_parents_score[
                parent.metadata["_id"]
            ]
        return sorted(parents, key=lambda x: -x.metadata["similarity_score"])

    def get(
        self,
        chunk_type: str
    ) -> list[Document]:
        chroma_db = self._get_appropriate_db(chunk_type)
        all_data = chroma_db.get()
        return [
            Document(page_content=doc, metadata=meta)
            for doc, meta in zip(
                all_data["documents"], all_data["metadatas"]
            )
        ]
