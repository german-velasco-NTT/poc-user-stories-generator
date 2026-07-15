from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "POC User Stories Generator"
    cors_origins: str = "http://localhost:4200,http://127.0.0.1:4200"
    max_upload_bytes: int = 10 * 1024 * 1024
    task_timeout_seconds: int = 900
    cursor_cli_command: str = "agent"
    cursor_model: str | None = None
    workspace_dir: str = "backend/workspace"
    uploads_dir: str = "backend/uploads"

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


settings = Settings()
