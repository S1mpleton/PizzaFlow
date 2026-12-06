from pydantic_settings import BaseSettings, SettingsConfigDict

EXPIRES_IN = 2200

class S3Settings(BaseSettings):
    s3_endpoint: str = "http://localhost:9000"
    s3_region: str = "us-east-1"
    s3_bucket: str = "default-bucket"

    aws_access_key_id: str = "localminioadmin"
    aws_secret_access_key: str = "local-development-password-123"

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
    )


settings = S3Settings()