from fastapi import APIRouter, Path
from rag_service.core.schemas import (
    ChunksAddedResponse,
    AddDocumentsRequest,
    AddDocumentData,
    GetChunksResponse,
    GetChunksRequest,
    GetChunksSearchResponse,
    SimilaritySearchRequest,
    CustomAddDocumentsRequest,
    ContextExpandRequest,
    DeleteChunksResponse
)
from rag_service.api.endpoint_helpers import (
    build_get_chunks_response,
    build_search_chunks_response
)
from rag_service.storage.chroma_store import ChromaVectorStore
from rag_service.core.chunker import LatexChunker
from typing import Annotated, Literal
from dishka.integrations.fastapi import FromDishka, DishkaRoute
from langchain_core.documents import Document


router = APIRouter(route_class=DishkaRoute)

@router.post(
    "/documents",
    response_model=ChunksAddedResponse,
    status_code=201
)
async def add_documents_to_index(
    data: AddDocumentsRequest,
    vector_store: FromDishka[ChromaVectorStore],
    chunker: FromDishka[LatexChunker]
):
    douments_info = data.documents
    docs_data = []
    for doc_info in douments_info:
        chunks_dict = await chunker.load_and_split(
            doc_info.file_path, doc_info.arxiv_id
        )
        parent_chunks = chunks_dict["parent_chunks"]
        child_chunks = chunks_dict["child_chunks"]
        parent_uuids = await vector_store.aadd_documents(parent_chunks, "parent")
        child_uuids = await vector_store.aadd_documents(child_chunks, "child")
        docs_data.append(
            AddDocumentData(
                arxiv_id=doc_info.arxiv_id,
                file_path=doc_info.file_path,
                num_parent_chunks=len(parent_chunks),
                num_child_chunks=len(child_chunks),
                parent_uuids=parent_uuids,
                child_uuids=child_uuids
            )
        )
    message = f"Успешно обработали {len(douments_info)} файлов и добавили чанки в индекс"
    return ChunksAddedResponse(
        message=message,
        num_added_docs=len(douments_info),
        docs_data=docs_data
    )


@router.post(
    "/chunks/{chunk_type}",
    response_model=GetChunksResponse
)
async def get_chunks_by_ids(
    request: GetChunksRequest,
    chunk_type: Annotated[
        Literal["parent", "child"],
        Path(description="Тип чанка: 'parent' или 'child'")
    ],
    vector_store: FromDishka[ChromaVectorStore]
):
    chunks = await vector_store.aget_by_ids(request.uuids, chunk_type)
    return build_get_chunks_response(chunks, chunk_type)


@router.get(
    "/chunks/{chunk_type}/all",
    response_model=GetChunksResponse
)
async def get_all_chunks(
    chunk_type: Annotated[
        Literal["parent", "child"],
        Path(description="Тип чанка: 'parent' или 'child'")
    ],
    vector_store: FromDishka[ChromaVectorStore]
):
    chunks = vector_store.get(chunk_type)
    return build_get_chunks_response(chunks, chunk_type)


@router.post(
    "/search/similarity",
    response_model=GetChunksSearchResponse
)
async def similarity_search(
    request: SimilaritySearchRequest,
    vector_store: FromDishka[ChromaVectorStore]
):
    search_results = await vector_store.asimilarity_search_with_score(
        query=request.query,
        k=request.k,
        filter=request.filter
    )
    return build_search_chunks_response(search_results, request)


@router.post(
    "/chunks/context/expand",
    response_model=GetChunksResponse
)
async def expand_chunks_context(
    request: ContextExpandRequest,
    vector_store: FromDishka[ChromaVectorStore]
):
    small_chunks = await vector_store.aget_by_ids(
        request.uuids,
        "child"
    )
    small_chunks_dict = {doc.metadata["_id"]: doc for doc in small_chunks}
    small_chunks_info = [
        (small_chunks_dict[uuid], score)
        for uuid, score
        in zip(request.uuids, request.similarity_scores)
    ]
    parent_chunks = await vector_store.aget_parent_chunks(small_chunks_info)
    return build_get_chunks_response(parent_chunks, chunk_type="parent")


@router.delete(
    "/chunks/{arxiv_id}",
    response_model=DeleteChunksResponse
)
async def delete_all_chunks(
    arxiv_id: Annotated[
        str,
        Path(description="arxiv_id статьи для удаления из индекса")
    ],
    vector_store: FromDishka[ChromaVectorStore]
):
    await vector_store.adelete(
        ids=None,
        chunk_type="parent",
        where={"arxiv_id": arxiv_id}
    )
    await vector_store.adelete(
        ids=None,
        chunk_type="child",
        where={"arxiv_id": arxiv_id}
    )
    return DeleteChunksResponse(
        arxiv_id=arxiv_id,
        status="success"
    )


@router.post(
    "/documents/from_scratch",
    status_code=201
)
async def add_documents_custom_to_index(
    request: CustomAddDocumentsRequest,
    vector_store: FromDishka[ChromaVectorStore]
):
    added_chunks = [
        Document(
            page_content=chunk_info.page_content,
            metadata=chunk_info.metadata
        )
        for chunk_info in request.documents
    ]

    _ = await vector_store.aadd_documents(added_chunks, "child")
