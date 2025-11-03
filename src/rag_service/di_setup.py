from rag_service.core.chunker import (
    LatexChunker,
    LatexChunkerConfig
)
from rag_service.storage.chroma_store import (
    ChromaVectorStore,
    ChromaVectorStoreConfig
)
from rag_service.api.config import Settings
from dishka import Provider, Scope, provide, make_async_container


class RAGProvider(Provider):
    scope = Scope.APP

    @provide
    def provide_chunker_config(
        self
    ) -> LatexChunkerConfig:
        return LatexChunkerConfig()  #type: ignore
    
    @provide
    def provide_vector_store_config(
        self
    ) -> ChromaVectorStoreConfig:
        return ChromaVectorStoreConfig()  #type: ignore

    @provide
    def provide_chunker(
        self,
        config: LatexChunkerConfig
    ) -> LatexChunker:
        return LatexChunker(config)

    @provide
    def provide_vector_store(
        self,
        config: ChromaVectorStoreConfig
    ) -> ChromaVectorStore:
        return ChromaVectorStore(config)
    
    @provide
    def provide_app_config(self) -> Settings:
        return Settings()  #type: ignore


rag_container = make_async_container(RAGProvider())
