import requests
from config import IPWHO_URL
from tools.base import Tool


class LocationTool(Tool):
    name = "get_location"
    keywords = [
        "onde estou", "minha localização", "minha cidade",
        "onde fico", "qual cidade estou",
        "meu ip", "qual ip", "qual é meu ip", "qual meu ip",
        "meu provedor", "qual provedor", "minha operadora", "meu isp",
    ]

    def execute(self, user_input: str) -> dict:
        data = requests.get(IPWHO_URL).json()
        conn = data.get("connection", {})
        return {
            "ip":       data.get("ip", "desconhecido"),
            "city":     data.get("city", "desconhecida"),
            "region":   data.get("region", ""),
            "country":  data.get("country", ""),
            "lat":      data.get("latitude"),
            "lon":      data.get("longitude"),
            "isp":      conn.get("isp", "desconhecido"),
            "org":      conn.get("org", ""),
        }

    def build_context(self, data: dict) -> str:
        return (
            f"IP: {data['ip']} | "
            f"Provedor: {data['isp']} ({data['org']}) | "
            f"Localização: {data['city']}, {data['region']}, {data['country']} "
            f"(lat: {data['lat']}, lon: {data['lon']})"
        )
