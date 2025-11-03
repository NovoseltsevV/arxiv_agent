from pydantic import BaseModel, Field
from typing import Optional, Tuple
from datetime import datetime


class QueryMetadata(BaseModel):
    """Схема метаинформации для поиска"""
    submitted_time: Optional[Tuple[datetime, datetime]] = Field(
        default=None,
        description=(
            "Промежуток времени публикации статей (начало и конец). "
            "Формат: ISO-8601, например '2024-01-01T00:00:00'. "
            "Если не указано — поиск за всё время."
        )
    )
    authors: Optional[list[str]] = Field(
        default=None,
        description=(
            "Список имён и фамилий авторов (в формате arXiv API). "
            "Если неизвестно — None для поиска по всем авторам."
        )
    )


class QuerySchema(BaseModel):
    """Схема для сохранения информации о запросах в arXiv"""
    queries: list[str] = Field(description="Список различных посиковых запросов")
    metadata: Optional[QueryMetadata] = Field(
        default=None,
        description="Опциональная информация для поиска"
    )
