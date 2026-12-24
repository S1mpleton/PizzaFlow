from pydantic_settings import BaseSettings, SettingsConfigDict


class CatalogSettings(BaseSettings):
    catalog_server_url: str = "127.0.0.1:50052"

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
    )


settings = CatalogSettings()
