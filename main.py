import requests
import json

OLLAMA_URL = "http://localhost:11434/api/generate"

# =========================
# CONFIG FIXA
# =========================
DEFAULT_LAT = -7.23
DEFAULT_LON = -39.31

# =========================
# TOOL (EXECUÇÃO CONTROLADA)
# =========================
def get_weather():
    url = f"https://api.open-meteo.com/v1/forecast?latitude={DEFAULT_LAT}&longitude={DEFAULT_LON}&current_weather=true"
    data = requests.get(url).json()
    return data.get("current_weather", {})

# =========================
# OLLAMA CALL
# =========================
def call_llm(prompt):
    r = requests.post(OLLAMA_URL, json={
        "model": "phi3",
        "prompt": prompt,
        "stream": False
    })
    return r.json()["response"]

# =========================
# 1. DECISOR (SEM JSON, SEM STRESS PRO PHI-3)
# =========================
def needs_weather(user_input):
    prompt = f"""
Responda APENAS com SIM ou NAO.

O usuário precisa de dados de clima para tomar decisão?

Usuário: {user_input}
"""
    response = call_llm(prompt).strip().lower()
    return "sim" in response

# =========================
# 2. RESPONDEDOR FINAL
# =========================
def respond(user_input, weather):
    prompt = f"""
Você é um assistente direto.

Use os dados de clima abaixo para responder.

Regras:
- máximo 3 frases
- seja direto
- não mencione APIs

Dados:
{weather}

Usuário:
{user_input}
"""
    return call_llm(prompt).strip()

# =========================
# ORQUESTRADOR (MCP SIMPLIFICADO E ESTÁVEL)
# =========================
def run(user_input):
    print("\n--- DECISÃO ---")

    if needs_weather(user_input):
        print("Tool: get_weather")

        weather = get_weather()
        print("Resultado:", weather)

        print("\n--- RESPOSTA FINAL ---")
        final = respond(user_input, weather)

        print(final)
        return final

    else:
        print("\n--- RESPOSTA DIRETA ---")
        return call_llm(user_input)

# =========================
# TESTE
# =========================
if __name__ == "__main__":
    print(run("Está calor agora? Devo ligar o ventilador?"))