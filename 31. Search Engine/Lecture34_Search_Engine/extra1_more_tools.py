# =====================================================================
#  EXTRA 1: two more tools, weather and calculator (no extra key)
#
#  RUN:    python extra1_more_tools.py
#  NEEDS:  GROQ_API_KEY in your .env file
# =====================================================================

import requests
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.tools import tool

load_dotenv()


# ---------- TOOL 1: Weather ----------
@tool
def get_weather(city: str):
    """Get the weather in a city right now."""

    # 1) Find where the city is on the map
    response = requests.get(
        "https://geocoding-api.open-meteo.com/v1/search",
        params={"name": city, "count": 1},
        timeout=20,
    )
    if response.status_code != 200:
        return "The weather service is busy. Try again later."

    data = response.json()
    if "results" not in data:
        return f"I don't know the city {city}."

    place = data["results"][0]

    # 2) Get the weather at that place
    settings = {
        "latitude": place["latitude"],
        "longitude": place["longitude"],
        "current": "temperature_2m,relative_humidity_2m,wind_speed_10m",
    }
    response = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params=settings,
        timeout=20,
    )
    if response.status_code != 200:
        return "The weather service is busy. Try again later."

    weather = response.json()["current"]
    temperature = weather["temperature_2m"]
    humidity = weather["relative_humidity_2m"]
    wind = weather["wind_speed_10m"]

    return f"{city}: {temperature} degrees Celsius, {humidity}% humidity, wind {wind} km/h"


# ---------- TOOL 2: Calculator ----------
@tool
def calculator(a: float, operation: str, b: float):
    """Do exact maths with two numbers. The operation must be one of: + - * /"""

    if operation == "+":
        answer = a + b
    elif operation == "-":
        answer = a - b
    elif operation == "*":
        answer = a * b
    elif operation == "/":
        if b == 0:
            return "You can't divide by zero."
        answer = a / b
    else:
        return "Unknown operation. Use one of: + - * /"

    return f"{answer}"


# ---------- The agent with both tools ----------
agent = create_agent(
    model="groq:openai/gpt-oss-20b",
    tools=[get_weather, calculator],
)

if __name__ == "__main__":
    questions = [
        "How warm is it in Surat right now?",
        "What is 48750 multiplied by 12?",
    ]

    for question in questions:
        result = agent.invoke({"messages": question})
        last_message = result["messages"][-1]

        print(f"Question: {question}")
        print(f"Answer: {last_message.text}")
        print("-" * 60)
