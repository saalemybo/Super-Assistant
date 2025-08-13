import os
from dotenv import load_dotenv

load_dotenv(override=True)

class Settings:
    GOOGLE_OAUTH_CLIENT_ID = os.getenv("GOOGLE_OAUTH_CLIENT_ID")
    GOOGLE_OAUTH_CLIENT_SECRET = os.getenv("GOOGLE_OAUTH_CLIENT_SECRET")
    GOOGLE_TOKEN_PATH = os.getenv("GOOGLE_TOKEN_PATH", "./token.json")
    DEFAULT_TZ = os.getenv("DEFAULT_TZ", "America/Los_Angeles")
    USER_EMAIL = os.getenv("USER_EMAIL", "")
    APP_HOST = os.getenv("APP_HOST", "0.0.0.0")
    APP_PORT = int(os.getenv("APP_PORT", "8000"))

settings = Settings()
