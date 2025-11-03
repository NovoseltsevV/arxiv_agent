import uvicorn
from shared import init_config
from rag_service.di_setup import rag_container
from rag_service.api.config import Settings
from rag_service.app import app
import asyncio


async def main():
    settings: Settings = await rag_container.get(Settings)

    config = uvicorn.Config(
            app,
            host=settings.host,
            port=settings.port,
            log_level="info",
        )
    server = uvicorn.Server(config)
    await server.serve()


if __name__ == "__main__":
    init_config("config.yaml")
    asyncio.run(main())
