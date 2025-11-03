from pydantic import BaseModel
from typing import Literal


class AddDocumentData(BaseModel):
    """Информация о чанках одного документа"""
    arxiv_id: str
    file_path: str
    num_parent_chunks: int
    num_child_chunks: int
    parent_uuids: list[str]
    child_uuids: list[str]


class DocumentInfo(BaseModel):
    arxiv_id: str
    file_path: str


class ChunkInfo(BaseModel):
    text: str
    chunk_type: str
    metadata: dict


class ChunkInfoWithSimilarity(ChunkInfo):
    similarity_score: float


class AddDocumentsRequest(BaseModel):
    """Модель для передачи информации о файлах"""
    documents: list[DocumentInfo]


class GetChunksRequest(BaseModel):
    uuids: list[str]


class SimilaritySearchRequest(BaseModel):
    query: str
    k: int
    filter: dict | None = None


class ContextExpandRequest(GetChunksRequest):
    similarity_scores: list[float]


class ChunksAddedResponse(BaseModel):
    """Ответ с информацией по добавленным документам"""
    message: str
    num_added_docs: int
    docs_data: list[AddDocumentData]


class GetChunksResponse(BaseModel):
    """Ответ с информацией по извлечённым чанкам"""
    chunks: list[ChunkInfo]


class GetChunksSearchResponse(BaseModel):
    query: str
    query_metadata: dict
    chunks: list[ChunkInfoWithSimilarity]


class DeleteChunksResponse(BaseModel):
    arxiv_id: str
    status: str


class CustomDocumentInfo(BaseModel):
    page_content: str
    metadata: dict


class CustomAddDocumentsRequest(BaseModel):
    documents: list[CustomDocumentInfo]
