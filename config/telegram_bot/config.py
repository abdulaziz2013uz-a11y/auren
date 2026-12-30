import os
from pathlib import Path

from dotenv import load_dotenv

ENV_PATH = Path(__file__).resolve().with_name(".env")
load_dotenv(ENV_PATH)

BOT_TOKEN = os.getenv("BOT_TOKEN")


def get_order_notification_credentials():
    return os.getenv("BOT_TOKEN"), os.getenv("ADMIN_CHAT_ID")