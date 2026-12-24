from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    database_url: str
    jwt_secret: str
    jwt_expire_minutes: int = 60
    admin_username: str
    admin_password: str
    viewer_username: str
    viewer_password: str
    seed_on_startup: bool = True


settings = Settings()
