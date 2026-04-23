import requests

OLLAMA_URL = "http://localhost:11434/api/generate"

# =========================
# CONFIG FIXA
# =========================
DEFAULT_LAT = -7.23
DEFAULT_LON = -39.31

# =========================
# TOOL (API REAL)
# =========================
def get_weather():
    url = (
        f"https://api.open-meteo.com/v1/forecast"
        f"?latitude={DEFAULT_LAT}&longitude={DEFAULT_LON}&current_weather=true"
    )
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
    return r.json()["response"].strip()

# =========================
# DECISOR (SEM LLM EM TOOL CALL)
# =========================
def needs_weather(user_input: str) -> bool:
    keywords = [
        "calor", "frio", "temperatura", "clima",
        "chuva", "tempo", "ventilador", "sol"
    ]
    return any(k in user_input.lower() for k in keywords)

# =========================
# INTERPRETADOR FINAL (LLM)
# =========================
def respond(user_input, weather):
    prompt = f"""
Você é um assistente direto.

REGRAS:
- responda em até 3 frases
- não repita frases
- seja objetivo
- não mencione APIs

DADOS DE CLIMA:
{weather}

PERGUNTA:
{user_input}
"""
    response = call_llm(prompt)

    # remove duplicação simples
    parts = response.split(". ")
    seen = set()
    clean = []

    for p in parts:
        if p not in seen:
            seen.add(p)
            clean.append(p)

    return ". ".join(clean).strip()

# =========================
# ORQUESTRADOR (MCP SIMPLES)
# =========================
def run(user_input: str):
    print("\n--- DECISÃO ---")

    if needs_weather(user_input):
        print("Tool: get_weather")

        weather = get_weather()
        print("Resultado:", weather)

        print("\n--- RESPOSTA FINAL ---")
        return respond(user_input, weather)

    else:
        print("Sem tool")

        return call_llm(user_input)

# =========================
# EXECUÇÃO
# =========================
if __name__ == "__main__":
    result = run("Está calor agora? Devo ligar o ventilador?")
    print("\n=== OUTPUT ===")
    print(result)