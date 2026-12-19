from pydantic_settings import BaseSettings, SettingsConfigDict


class PricingSettings(BaseSettings):
    pricing_server_url: str = "127.0.0.1:50051"

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
    )


settings = PricingSettings()
