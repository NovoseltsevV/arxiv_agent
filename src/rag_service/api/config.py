from concoction import Configuration
from pydantic import BaseModel


@Configuration("app.service_config")
class Settings(BaseModel):
    port: int
    host: str
