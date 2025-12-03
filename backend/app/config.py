from pydantic import BaseSettings, Field


class Settings(BaseSettings):
    database_url: str = Field(
        default="postgresql://weatherai:weatherai@db:5432/weatherai",
        alias="DATABASE_URL",
    )
    redis_url: str = Field(default="redis://redis:6379/0", alias="REDIS_URL")
    ingestion_schedule_minutes: int = Field(
        default=5, alias="INGESTION_SCHEDULE_MINUTES"
    )
    met_source_url: str = Field(default="", alias="MET_SOURCE_URL")
    source_name: str = Field(default="met-dept", alias="SOURCE_NAME")

    class Config:
        env_file = "../.env"


settings = Settings()
