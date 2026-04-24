import requests
from config import OLLAMA_URL, OLLAMA_MODEL


def call_llm(prompt: str) -> str:
    r = requests.post(OLLAMA_URL, json={
        "model": OLLAMA_MODEL,
        "prompt": prompt,
        "stream": False,
    })
    return r.json()["response"].strip()
