from functools import lru_cache
from pydantic import EmailStr, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file='.env', env_file_encoding='utf-8', extra='ignore')

    secret_key: str = Field('change-me-access', alias='SECRET_KEY', description='JWT signing secret for access tokens')
    refresh_secret_key: str = Field('change-me-refresh', alias='REFRESH_SECRET_KEY', description='Secret used to hash refresh tokens')
    access_token_expire_minutes: int = Field(15, alias='ACCESS_TOKEN_EXPIRE_MINUTES')
    refresh_token_expire_days: int = Field(14, alias='REFRESH_TOKEN_EXPIRE_DAYS')
    token_algorithm: str = Field('HS256', alias='TOKEN_ALGORITHM')
    refresh_cookie_name: str = Field('onora_refresh_token', alias='REFRESH_TOKEN_COOKIE_NAME')
    cookie_secure: bool = Field(False, alias='REFRESH_COOKIE_SECURE')
    cookie_samesite: str = Field('lax', alias='REFRESH_COOKIE_SAMESITE')
    cookie_domain: str | None = Field(None, alias='REFRESH_COOKIE_DOMAIN')

    cors_origins: list[str] = Field(default_factory=lambda: ['http://localhost:3000'], alias='CORS_ORIGINS')
    initial_admin_email: EmailStr | None = Field(None, alias='INITIAL_ADMIN_EMAIL')
    initial_admin_name: str | None = Field(None, alias='INITIAL_ADMIN_NAME')
    initial_admin_password: str | None = Field(None, alias='INITIAL_ADMIN_PASSWORD')
    initial_admin_password_hash: str | None = Field(None, alias='INITIAL_ADMIN_PASSWORD_HASH')


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
