from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    database_url: str = "postgresql://rabbit_user:rabbit_password@localhost:5432/rabbit_ingestion"
    rabbitmq_url: str = "amqp://rabbit_user:rabbit_password@localhost:5672/"
    github_webhook_secret: str = "your_super_secret_here"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

settings = Settings()
