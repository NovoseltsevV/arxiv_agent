from arxiv_mcp_server.clients import arxiv_client
from arxiv_mcp_server.schemas import QueryMetadata, QuerySchema
from urllib.parse import urlparse
import arxiv


def extract_arxiv_id_from_url(url: str) -> str:
    if '/' not in url:
        return url
    path = urlparse(url).path
    arxiv_id = path.split('/')[-1]
    return arxiv_id


class SearchTool:
    def __init__(self, max_results_per_query: int):
        self.max_results_per_query = max_results_per_query

    def _preprocess_metadata(
            self,
            query: str,
            metadata: QueryMetadata | None
    ) -> str:
        query_str = f"{query}"
        if metadata is not None:
            if metadata.authors is not None:
                authors_list = [f'au:"{author}"' for author in metadata.authors]
                authors_str = ' OR '.join(authors_list)
                query_str = query_str + f" AND ({authors_str})"
            if metadata.submitted_time is not None:
                start_time, finish_time = metadata.submitted_time
                start_time_format = start_time.strftime("%Y%m%d%H%M")
                finish_time_format = finish_time.strftime("%Y%m%d%H%M")
                time_str = f"submittedDate:[{start_time_format} TO {finish_time_format}]"
                query_str = query_str + f" AND ({time_str})"
        return query_str

    def _format_result(self, result: arxiv.Result) -> dict:
        return {
            "title": result.title,
            "authors": [author.name for author in result.authors],
            "summary": result.summary,
            "published": result.published.strftime("%Y-%m-%d"),
            "url": result.entry_id,
            "arxiv_id": extract_arxiv_id_from_url(result.entry_id)
        }

    async def search_papers(self, query_schema: QuerySchema) -> list[dict]:
        """
        Ищет и возвращает список метаданных научных статей с arXiv.

        Осуществляет поиск по заданным запросам и фильтрам (метаданным).
        Каждая статья в возвращаемом списке представлена словарем с основной информацией.

        **Возвращаемый формат (list[dict])**
        Каждый словарь содержит следующие поля:
        - **Название** (str): Полное название статьи.
        - **Авторы** (list[str]): Список авторов.
        - **Абстракт** (str): Краткое содержание статьи.
        - **Дата публикации** (str): Дата первой публикации.
        - **URL** (str): Прямая ссылка на страницу статьи на arXiv.
        - **arXiv_id** (str): Уникальный идентификатор статьи в системе arXiv.
        """
        total_results = []
        for base_query in query_schema.queries:
            preprocess_query = self._preprocess_metadata(
                base_query,
                query_schema.metadata
            )
            search = arxiv.Search(
                query=preprocess_query,
                max_results=self.max_results_per_query,
                sort_by=arxiv.SortCriterion.Relevance
            )
            results = list(arxiv_client.results(search))
            total_results.extend(
                [self._format_result(result) for result in results]
            )
        return total_results
