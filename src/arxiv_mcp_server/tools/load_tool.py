from arxiv_mcp_server.clients import arxiv_client
from arxiv_mcp_server.tools.search_tool import (
    extract_arxiv_id_from_url
)
from fastmcp.exceptions import ToolError
import aiohttp
from pathlib import Path
import arxiv
import tarfile
import os


class LoadTool:
    def __init__(self, base_dir: str):
        self.base_dir = Path(base_dir)

    async def _load_paper_latex(
            self,
            arxiv_id: str,
            sub_directory: str
    ) -> Path:
        save_path = self.base_dir / sub_directory
        os.makedirs(save_path, exist_ok=True)
        try:
            save_path.resolve().relative_to(self.base_dir.resolve())
        except ValueError:
            raise PermissionError(
                f"Ошибка: Доступ по пути '{save_path}' вне базовой директории запрещён"
            )
        
        archive_url = f"https://arxiv.org/e-print/{arxiv_id}"
        archive_path = save_path / f"{arxiv_id}.tar.gz"
        async with aiohttp.ClientSession() as session:
            async with session.get(archive_url) as response:
                if response.status != 200:
                    raise ValueError(
                        f"Ошибка: не удалось скачать архив. Статус {response.status}, сообщение {response.text}"
                    )
                content = await response.read()
                with open(archive_path, "wb") as f:
                    f.write(content)
        
        with tarfile.open(archive_path, "r:gz") as tar:
            tar.extractall(path=save_path)
        
        os.remove(archive_path)
        return save_path

    async def load_paper(
            self,
            paper_id: str,
            sub_directory: str
    ) -> dict:
        """
        Скачивает LaTeX-исходники (в формате .tar.gz) и PDF-статью с arXiv, 
        сохраняет их в указанную поддиректорию.

        Полный путь сохранения формируется из безопасной базовой директории 
        (настроенной на сервере) и предоставленной поддиректории.
        LaTeX-исходники распаковываются в выбранную поддиректорию.

        **Параметры:**
        - paper_id (str): Идентификатор статьи arXiv или её полный URL.
        - sub_directory (str): Название поддиректории, куда будут сохранены файлы. 
        Необходимо указывать это, чтобы семантически организовать загрузки. 
        Например: 'reports/Q3_2025' или 'embeddings'.

        **Возвращаемый формат:**
        В случае успеха (dict): Словарь, где
            **ключ** — это идентификатор arXiv (str)
            **значение** — словарь с путями:
                - 'latex_dir' (str): Путь к распакованной директории с LaTeX-исходниками
                - 'pdf' (str): Путь к сохраненному PDF-файлу.

        В случае ошибки (str): Возвращает строку с описанием ошибки.
        """
        arxiv_id = extract_arxiv_id_from_url(paper_id)
        save_path = await self._load_paper_latex(arxiv_id, sub_directory)
        try:
            paper = next(
                arxiv_client.results(arxiv.Search(id_list=[arxiv_id]))
            )
            filename = paper.download_pdf(dirpath=str(save_path))

            return {arxiv_id: filename}
        except StopIteration:
            raise ToolError(
                f"Ошибка: Статья с ID/URL '{paper_id}' не найдена на arXiv."
            )
        except Exception as e:
            raise ToolError(f"Ошибка при загрузке статьи: {e}")
