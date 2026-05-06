import os
from dotenv import load_dotenv

load_dotenv()

VK_CONFIRMATION_TOKEN: str = os.environ["VK_CONFIRMATION_TOKEN"]
VK_SECRET_KEY: str = os.getenv("VK_SECRET_KEY", "")
VK_API_TOKEN: str = os.environ["VK_API_TOKEN"]
VK_API_VERSION: str = os.getenv("VK_API_VERSION", "5.199")

GOOGLE_SERVICE_ACCOUNT_JSON: str = os.getenv("GOOGLE_SERVICE_ACCOUNT_JSON", "service_account.json")
GOOGLE_SERVICE_ACCOUNT_JSON_CONTENT: str = os.getenv("GOOGLE_SERVICE_ACCOUNT_JSON_CONTENT", "")
SPREADSHEET_ID: str = os.environ["SPREADSHEET_ID"]

OPENROUTER_API_KEY: str = os.environ["OPENROUTER_API_KEY"]
OPENROUTER_MODEL: str = os.getenv("OPENROUTER_MODEL", "openai/gpt-4o-mini")

SUMMARY_INTERVAL_MINUTES: int = int(os.getenv("SUMMARY_INTERVAL_MINUTES", "60"))

PORT: int = int(os.getenv("PORT", "8000"))
