OLLAMA_URL   = "http://localhost:11434/api/generate"
OLLAMA_MODEL = "phi3"

IPWHO_URL     = "https://ipwho.is/"
OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"
GEOCODING_URL  = "https://geocoding-api.open-meteo.com/v1/search"

# Limiares para cidades quentes (contexto nordeste)
APPLIANCES = {
    "ventilador":      {"on": 25, "off": 22},
    "ar condicionado": {"on": 32, "off": 28},
}

OUTPUT_BLACKLIST = [
    "Questão de Nível",
    "REGRAS ADDITIONAIS",
    "Instrucción",
    "Você é um assistente direto especializado",
    "REGRAS",
    "Assistant:",
]
