from pydantic_settings import BaseSettings
import os

class Settings(BaseSettings):
    GROQ_API_KEY: str
    GROQ_TEXT_MODEL_NAME: str
    URL_DATA: str = "./app/data/nuite/database.pdf"

    class Config:
        env_file = f".env.{os.getenv('ENVIRONMENT', 'dev')}"

settings = Settings()
