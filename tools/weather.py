import re
import requests
from config import OPEN_METEO_URL, GEOCODING_URL, IPWHO_URL, APPLIANCES
from tools.base import Tool


_CONNECTORS = r"(?:do|da|de|dos|das|e)"
_WORD       = r"[A-ZÁÉÍÓÚÂÊÔÃÕÇ][a-záéíóúâêôãõç]+"
_CITY       = rf"({_WORD}(?:\s+(?:{_CONNECTORS}\s+)?{_WORD})*)"

def extract_city(user_input: str) -> str | None:
    triggers = [r"\bem\s+", r"\bna\s+(?:cidade\s+de\s+)?", r"\bde\s+", r"\bpara\s+"]
    for trigger in triggers:
        m = re.search(trigger + _CITY, user_input)
        if m:
            return m.group(1)
    return None


def _geocode_candidates(city: str) -> list[str]:
    """Gera candidatos removendo sufixos de estado ('do Maranhão', 'de São Paulo', etc.)."""
    candidates = [city]
    current = city
    while True:
        m = re.search(r'^(.*)\s+(?:do|da|de|dos|das)\s+\S+$', current)
        if m:
            current = m.group(1).strip()
            candidates.append(current)
        else:
            break
    return candidates


def geocode_city(city: str) -> dict | None:
    for candidate in _geocode_candidates(city):
        results = requests.get(
            GEOCODING_URL, params={"name": candidate, "count": 1, "language": "pt"}
        ).json().get("results", [])
        if results:
            r = results[0]
            return {
                "city":    r.get("name", candidate),
                "region":  r.get("admin1", ""),
                "country": r.get("country", ""),
                "lat":     r["latitude"],
                "lon":     r["longitude"],
            }
    return None


def get_location_by_ip() -> dict:
    data = requests.get(IPWHO_URL).json()
    return {
        "city":    data.get("city", "desconhecida"),
        "region":  data.get("region", ""),
        "country": data.get("country", ""),
        "lat":     data.get("latitude"),
        "lon":     data.get("longitude"),
    }


def resolve_location(user_input: str) -> dict:
    city = extract_city(user_input)
    if city:
        result = geocode_city(city)
        if result:
            return result
    return get_location_by_ip()


def decide_appliance(temp: float, appliance: str) -> str:
    t = APPLIANCES.get(appliance)
    if not t:
        return "desconhecido"
    if temp >= t["on"]:
        return "ligar"
    if temp <= t["off"]:
        return "desligar"
    return "opcional"


class WeatherTool(Tool):
    name = "get_weather"
    keywords = [
        "calor", "frio", "clima", "temperatura", "chuva",
        "tempo", "ventilador", "sol", "ar condicionado",
    ]

    def execute(self, user_input: str) -> dict:
        location = resolve_location(user_input)
        url = (
            f"{OPEN_METEO_URL}"
            f"?latitude={location['lat']}&longitude={location['lon']}&current_weather=true"
        )
        weather = requests.get(url).json().get("current_weather", {})
        weather["_location"] = location
        return weather

    def build_context(self, data: dict) -> str:
        city = data.get("_location", {}).get("city", "local")
        temp = data.get("temperature", "?")
        wind = data.get("windspeed", "?")
        return f"Cidade: {city} | Temperatura: {temp}°C | Vento: {wind} km/h"

    def extra(self, data: dict, user_input: str) -> str:
        temp  = data.get("temperature", 0)
        lower = user_input.lower()

        asks_fan = "ventilador" in lower
        asks_ac  = any(k in lower for k in ["ar condicionado", "ar-condicionado"])

        targets = []
        if asks_fan or not asks_ac:
            targets.append("ventilador")
        if asks_ac or not asks_fan:
            targets.append("ar condicionado")

        return " | ".join(
            f"{t.capitalize()}: {decide_appliance(temp, t)}" for t in targets
        )
