from abc import ABC, abstractmethod
from langchain_core.documents import Document
from typing import Optional, Any
from collections.abc import Sequence


class VectorStore(ABC):

    @abstractmethod
    async def aadd_documents(
        self,
        documents: Sequence[Document],
        **kwargs: Any
    ) -> list[str]:
        pass

    @abstractmethod
    async def adelete(
        self,
        ids: Optional[list[str]],
        **kwargs: Any
    ) -> Optional[bool]:
        pass

    @abstractmethod
    async def asimilarity_search_with_score(
        self,
        query: str,
        k: int,
        **kwargs: Any
    ) -> list[tuple[Document, float]]:
        pass

    @abstractmethod
    async def aget_by_ids(
        self,
        ids: Sequence[str],
        **kwargs: Any
    ) -> list[Document]:
        pass

    @abstractmethod
    def get(
        self,
        **kwargs: Any
    ) -> dict[str, Any] | Sequence[Document]:
        pass
