from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Database
    database_url: str = "postgresql+asyncpg://medvision:medvision_secret@localhost:5432/medvision"
    database_url_sync: str = "postgresql://medvision:medvision_secret@localhost:5432/medvision"

    # Redis
    redis_url: str = "redis://localhost:6379/0"

    # API
    secret_key: str = "dev-secret-key"
    api_v1_prefix: str = "/api/v1"
    cors_origins: str = "http://localhost:3000"
    upload_dir: str = "./uploads"
    max_upload_size_mb: int = 10

    # ML
    ml_device: str = "cpu"
    clip_model: str = "openai/clip-vit-base-patch32"
    ocr_languages: str = "en,ru"
    confidence_threshold: float = 0.6

    # ETL
    etl_data_dir: str = "./data/etl"
    dailymed_url: str = "https://dailymed-data.nlm.nih.gov/public-release-files"
    rxnorm_url: str = "https://download.nlm.nih.gov/rxnorm/RxNorm/full"

    @property
    def cors_origins_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",")]

    @property
    def ocr_languages_list(self) -> list[str]:
        return [lang.strip() for lang in self.ocr_languages.split(",")]


settings = Settings()
