import os
import json
import requests
from dotenv import load_dotenv
from openai import OpenAI
from rich.console import Console
from rich.panel import Panel

# Load environment variables
load_dotenv()

console = Console()

class WeatherAgent:
    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            console.print("[bold red]Error:[/bold red] OPENAI_API_KEY not found in environment variables.")
            console.print("Please create a .env file with your OPENAI_API_KEY.")
            self.client = None
        else:
            self.client = OpenAI(api_key=self.api_key)

        self.tools = [
            {
                "type": "function",
                "function": {
                    "name": "get_weather_forecast",
                    "description": "Get the weather forecast for a specific city.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "city": {
                                "type": "string",
                                "description": "The name of the city to get the weather for (e.g., 'London', 'New York').",
                            },
                        },
                        "required": ["city"],
                    },
                },
            }
        ]

    def get_coordinates(self, city_name):
        """Fetches coordinates for a city using Open-Meteo Geocoding API."""
        try:
            url = f"https://geocoding-api.open-meteo.com/v1/search?name={city_name}&count=1&language=en&format=json"
            response = requests.get(url)
            response.raise_for_status()
            data = response.json()
            
            if not data.get("results"):
                return None, None
            
            location = data["results"][0]
            return location["latitude"], location["longitude"]
        except Exception as e:
            console.print(f"[red]Error fetching coordinates: {e}[/red]")
            return None, None

    def get_weather_forecast(self, city):
        """Fetches weather forecast using Open-Meteo Weather API."""
        console.print(f"[cyan]Fetching weather for {city}...[/cyan]")
        
        lat, lon = self.get_coordinates(city)
        if lat is None or lon is None:
            return f"Could not find coordinates for {city}."

        try:
            url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current=temperature_2m,weather_code,wind_speed_10m&daily=temperature_2m_max,temperature_2m_min&timezone=auto"
            response = requests.get(url)
            response.raise_for_status()
            data = response.json()

            current = data.get("current", {})
            daily = data.get("daily", {})
            
            temp = current.get("temperature_2m")
            wind = current.get("wind_speed_10m")
            max_temp = daily.get("temperature_2m_max", ["N/A"])[0]
            min_temp = daily.get("temperature_2m_min", ["N/A"])[0]
            
            # Simple weather code mapping (WMO code)
            weather_code = current.get("weather_code")
            weather_desc = "Unknown"
            if weather_code == 0: weather_desc = "Clear sky"
            elif weather_code in [1, 2, 3]: weather_desc = "Partly cloudy"
            elif weather_code in [45, 48]: weather_desc = "Fog"
            elif weather_code in [51, 53, 55]: weather_desc = "Drizzle"
            elif weather_code in [61, 63, 65]: weather_desc = "Rain"
            elif weather_code in [71, 73, 75]: weather_desc = "Snow"
            elif weather_code in [95, 96, 99]: weather_desc = "Thunderstorm"

            report = (
                f"Weather in {city}:\n"
                f"- Condition: {weather_desc}\n"
                f"- Temperature: {temp}°C\n"
                f"- High: {max_temp}°C / Low: {min_temp}°C\n"
                f"- Wind Speed: {wind} km/h"
            )
            return report

        except Exception as e:
            return f"Error fetching weather data: {str(e)}"

    def process_request(self, user_input):
        if not self.client:
            return "Agent not initialized correctly (missing API key)."

        messages = [{"role": "system", "content": "You are a helpful weather assistant. Use the supplied tools to fetch weather data."},
                    {"role": "user", "content": user_input}]

        try:
            response = self.client.chat.completions.create(
                model="gpt-4o",
                messages=messages,
                tools=self.tools,
                tool_choice="auto",
            )

            response_message = response.choices[0].message
            tool_calls = response_message.tool_calls

            if tool_calls:
                messages.append(response_message)
                
                for tool_call in tool_calls:
                    function_name = tool_call.function.name
                    function_args = json.loads(tool_call.function.arguments)
                    
                    if function_name == "get_weather_forecast":
                        function_response = self.get_weather_forecast(
                            city=function_args.get("city")
                        )
                        
                        messages.append({
                            "tool_call_id": tool_call.id,
                            "role": "tool",
                            "name": function_name,
                            "content": function_response,
                        })
                
                second_response = self.client.chat.completions.create(
                    model="gpt-4o",
                    messages=messages,
                )
                return second_response.choices[0].message.content
            else:
                return response_message.content

        except Exception as e:
            return f"Error processing request: {str(e)}"

def main():
    agent = WeatherAgent()
    
    console.print(Panel.fit("[bold blue]Weather AI Agent[/bold blue]\nType 'exit' to quit."))
    
    while True:
        user_input = console.input("[bold green]You:[/bold green] ")
        if user_input.lower() in ['exit', 'quit']:
            break
        
        if not user_input.strip():
            continue

        with console.status("[bold yellow]Thinking...[/bold yellow]"):
            response = agent.process_request(user_input)
        
        console.print(f"[bold purple]Agent:[/bold purple] {response}")

if __name__ == "__main__":
    main()
