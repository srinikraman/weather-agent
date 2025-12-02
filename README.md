# Weather AI Agent

A simple Python-based AI agent that checks the weather forecast for a given city using natural language input. It uses **OpenAI's GPT models** for understanding user requests and **Open-Meteo APIs** for fetching real-time weather data (no weather API key required!).

## Features

- **Natural Language Interface**: Ask for the weather in plain English (e.g., "What's the weather like in Paris today?").
- **Real-time Data**: Fetches current temperature, conditions, highs/lows, and wind speed.
- **No Weather API Key Needed**: Uses the free Open-Meteo API.
- **Rich Terminal Output**: Uses the `rich` library for a beautiful command-line interface.

## Prerequisites

- Python 3.8 or higher
- An OpenAI API Key

## Installation

1.  **Clone the repository** (if you haven't already):
    ```bash
    git clone <repository-url>
    cd Weather-Agent
    ```

2.  **Install dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

3.  **Set up Environment Variables**:
    Create a `.env` file in the root directory and add your OpenAI API key:
    ```env
    OPENAI_API_KEY=sk-your_api_key_here
    ```

## Usage

Run the agent script:

```bash
python weather_agent.py
```

### Example Interaction

```text
Weather AI Agent
Type 'exit' to quit.

You: How is the weather in Tokyo?
Thinking...
Fetching weather for Tokyo...
Agent: The weather in Tokyo is currently experiencing rain with a temperature of 18.5°C. The high for today is 20.1°C and the low is 15.2°C. Wind speed is around 12 km/h.
```

## How it Works

1.  **Input Processing**: The `WeatherAgent` uses OpenAI's function calling capability to determine if the user is asking for weather information.
2.  **Tool Execution**: If a weather request is detected, the agent extracts the city name and calls the `get_weather_forecast` tool.
    -   It first resolves the city name to coordinates (Latitude/Longitude) using the Open-Meteo Geocoding API.
    -   Then, it fetches the forecast using the Open-Meteo Weather API.
3.  **Response Generation**: The raw weather data is fed back to the LLM, which generates a natural language response for the user.

## Customization

You can modify `weather_agent.py` to:
-   Add more tools (e.g., check time, currency conversion).
-   Change the system prompt to give the agent a different personality.
-   Use a different model (e.g., `gpt-3.5-turbo` instead of `gpt-4o`).
