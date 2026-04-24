import requests

OLLAMA_URL = "http://localhost:11434/api/generate"

# =========================
# CONFIG FIXA
# =========================
DEFAULT_LAT = -7.23
DEFAULT_LON = -39.31

# =========================
# TOOL REAL
# =========================
def get_weather():
    url = (
        "https://api.open-meteo.com/v1/forecast"
        f"?latitude={DEFAULT_LAT}&longitude={DEFAULT_LON}&current_weather=true"
    )
    data = requests.get(url).json()
    return data.get("current_weather", {})

# =========================
# CALL OLLAMA
# =========================
def call_llm(prompt):
    r = requests.post(OLLAMA_URL, json={
        "model": "phi3",
        "prompt": prompt,
        "stream": False
    })
    return r.json()["response"].strip()

# =========================
# LIMPEZA DE RESPOSTA (ANTI DRIFT)
# =========================
def clean_output(text):
    blacklist = [
        "Questão de Nível",
        "REGRAS ADDITIONAIS",
        "Instrucción",
        "Você é um assistente direto especializado",
        "REGRAS",
        "Assistant:"
    ]

    for b in blacklist:
        text = text.replace(b, "")

    return text.strip()

# =========================
# 🔧 NOVA REGRA OBJETIVA (CORREÇÃO PRINCIPAL)
# =========================
def ac_decision(weather):
    temp = weather.get("temperature", 0)

    # regra física simples e estável
    if temp <= 23:
        return "off"
    elif temp >= 27:
        return "on"
    else:
        return "optional"

# =========================
# RESPOSTA FINAL CONTROLADA (CORRIGIDA)
# =========================
def respond(user_input, weather):
    temp = weather.get("temperature", 0)
    decision = ac_decision(weather)

    prompt = f"""
Responda de forma direta.

REGRAS:
- máximo 2 frases
- sem explicações longas
- sem inventar regras de temperatura

DADOS:
Temperatura: {temp}°C
Decisão do sistema: {decision}

PERGUNTA:
{user_input}
"""

    raw = call_llm(prompt)
    raw = clean_output(raw)

    # corte de segurança
    sentences = raw.split(". ")
    return ". ".join(sentences[:2]).strip()

# =========================
# DECISOR SIMPLES (MANTIDO)
# =========================
def needs_weather(user_input: str) -> bool:
    keywords = [
        "calor", "frio", "clima", "temperatura",
        "chuva", "tempo", "ventilador", "sol", "ar condicionado"
    ]
    return any(k in user_input.lower() for k in keywords)

# =========================
# ORQUESTRADOR (MCP SIMPLES E ESTÁVEL)
# =========================
def run(user_input):
    print("\n--- DECISÃO ---")

    if needs_weather(user_input):
        print("Tool: get_weather")

        weather = get_weather()
        print("Resultado:", weather)

        print("\n--- RESPOSTA FINAL ---")
        final = respond(user_input, weather)

        print("\n=== OUTPUT ===")
        print(final)
        return final

    else:
        print("Sem tool")
        return call_llm(user_input)

# =========================
# EXECUÇÃO
# =========================
if __name__ == "__main__":
    # run("Está frio agora? Devo desligar o ar condicionado?")
    run("Está quente agora? Devo ligar o ventilador?")