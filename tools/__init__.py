from tools.location import LocationTool
from tools.weather import WeatherTool

# Ordem importa: primeiro match vence
TOOLS = [
    LocationTool(),
    WeatherTool(),
]
