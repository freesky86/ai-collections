import os

from dotenv import load_dotenv
from openai import OpenAI


def create_ai_client():
    load_dotenv()

    api_key = os.getenv("DEEPSEEK_API_KEY")
    if not api_key:
        raise RuntimeError("Missing required environment variable: DEEPSEEK_API_KEY")

    model = os.getenv("DEEPSEEK_MODEL")
    if not model:
        raise RuntimeError("Missing required environment variable: DEEPSEEK_MODEL")

    client = OpenAI(
        api_key=api_key,
        base_url="https://api.deepseek.com",
    )
    return client, model