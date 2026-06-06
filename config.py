from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    APP_NAME: str = "IoTMonitorCenter"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    DATABASE_URL: str = "sqlite:///./iot_monitor.db"
    SECRET_KEY: str = "iot-monitor-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 480
    DEFAULT_PAGE_SIZE: int = 20

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()