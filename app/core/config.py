

from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):

    postgres_user: str= "postgres"
    postgres_password: str = "Tomato7810"
    postgres_db: str = "food_store_tpi"
    postgres_host: str= "localhost"
    postgres_port: int = 5432



    @property
    def DATABASE_URL(self) -> str:

        """
        Construye la URL de conexion a PostgresSQL
        Las pruebas no la usan
        """


        return (
            f"postgresql://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )

    SECRET_KEY: str = Field(min_length=32)
    ALGORITHM: str= "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    FRONTEND_ORIGIN: str = "http://localhost:5173"

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "extra" : "ignore"
    }


settings = Settings()