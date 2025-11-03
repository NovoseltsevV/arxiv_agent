from rag_service.di_setup import rag_container
from dishka.integrations.fastapi import setup_dishka
from rag_service.api.vector_index_router import router
from fastapi import FastAPI
from dishka import AsyncContainer


def create_app(container: AsyncContainer):
    title = "rag-service"
    app = FastAPI(
        title=title,
        docs_url="/api/swagger"
    )
    app.include_router(router)
    setup_dishka(container, app)
    return app


app = create_app(rag_container)
