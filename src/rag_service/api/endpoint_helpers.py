from langchain_core.documents import Document
from rag_service.core.schemas import (
    ChunkInfo,
    GetChunksResponse,
    ChunkInfoWithSimilarity,
    SimilaritySearchRequest,
    GetChunksSearchResponse
)


def build_get_chunks_response(
    chunks: list[Document],
    chunk_type: str
) -> GetChunksResponse:
    response_data = [
        ChunkInfo(
            text=chunk.page_content,
            chunk_type=chunk_type,
            metadata=chunk.metadata
        )
        for chunk in chunks
    ]
    return GetChunksResponse(chunks=response_data)


def build_search_chunks_response(
    search_results: list[tuple[Document, float]],
    request: SimilaritySearchRequest
) -> GetChunksSearchResponse:
    response_data = [
        ChunkInfoWithSimilarity(
            text=chunk.page_content,
            chunk_type="child",
            metadata=chunk.metadata,
            similarity_score=score
        )
        for chunk, score in search_results
    ]
    return GetChunksSearchResponse(
        chunks=response_data,
        query=request.query,
        query_metadata={
            "k": request.k,
            "filter": request.filter
        }
    )
