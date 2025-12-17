from pydantic.v1 import BaseSettings


class Config(BaseSettings):
    SQLITE_DB_PATH: str
    STATIC_API_KEY: str
    
    PAGINATION_LIMIT: int = 200

    class Config:
        env_file = ".env.example"


config: Config = Config()

