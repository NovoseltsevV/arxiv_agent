from langchain_text_splitters import LatexTextSplitter
from langchain_core.documents import Document
from concoction import Configuration
from pydantic import BaseModel
import uuid


@Configuration("app.chunking_config")
class LatexChunkerConfig(BaseModel):
    parent_max_symbols: int
    child_max_symbols: int
    child_overlap: int


class LatexChunker():
    def __init__(
        self,
        config: LatexChunkerConfig
    ) -> None:
        self.parent_splitter = LatexTextSplitter(
            chunk_size=config.parent_max_symbols
        )

        self.child_splitter = LatexTextSplitter(
            chunk_size=config.child_max_symbols,
            chunk_overlap=config.child_overlap
        )
    
    async def _load_tex_file(
            self,
            file_path: str,
            arxiv_id: str
    ) -> Document:
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                tex_content = f.read()

            document = Document(
                page_content=tex_content,
                metadata={"file_path": file_path, "arxiv_id": arxiv_id}
            )
            return document
        except:
            raise Exception(f"Ошибка при загрузке файла {file_path}")
    
    async def load_and_split(
        self,
        file_path: str,
        arxiv_id: str
    ) -> dict[str, list[Document]]:
        document = await self._load_tex_file(file_path, arxiv_id)
        parent_chunks = self.parent_splitter.split_documents([document])
        children_chunks = []
        for parent in parent_chunks:
            children = self.child_splitter.split_documents([parent])
            parent_id = str(uuid.uuid4())
            parent.metadata["_id"] = parent_id
            child_ids = []
            for child in children:
                child.metadata["parent_id"] = parent_id
                child_id = str(uuid.uuid4())
                child.metadata["_id"] = child_id
                child_ids.append(child_id)
                children_chunks.append(child)
            parent.metadata["child_ids"] = ",".join(child_ids)
        return {
            "parent_chunks": parent_chunks,
            "child_chunks": children_chunks
        }
