import ollama
import json

# ---- TOOL ----
def get_weather(city):
    # Step 1: Convert city → lat/lon
    geo_url = f"https://geocoding-api.open-meteo.com/v1/search?name={city}"
    geo_res = requests.get(geo_url).json()

    if "results" not in geo_res:
        return {"error": "City not found"}

    lat = geo_res["results"][0]["latitude"]
    lon = geo_res["results"][0]["longitude"]

    # Step 2: Get weather
    weather_url = (
        f"https://api.open-meteo.com/v1/forecast?"
        f"latitude={lat}&longitude={lon}"
        f"&current_weather=true"
    )

    weather_res = requests.get(weather_url).json()

    current = weather_res["current_weather"]

    return {
        "city": city,
        "temperature": current["temperature"],
        "wind_speed": current["windspeed"],
        "condition_code": current["weathercode"]
    }

def decode_weather(code):
    mapping = {
        0: "Clear sky",
        1: "Mainly clear",
        2: "Partly cloudy",
        3: "Overcast",
        61: "Rain",
        63: "Moderate rain",
        65: "Heavy rain"
    }
    return mapping.get(code, "Unknown")

# ---- AGENT ----
import ollama
import json

def run_agent(user_input):
    system_prompt = """
You are an AI agent.

If user asks about weather, respond ONLY in JSON:
{
  "tool": "get_weather",
  "arguments": {"city": "city_name"}
}

Otherwise respond normally.
"""

    # STEP 1: Ask model
    response = ollama.chat(
        model="llama3",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_input}
        ]
    )

    content = response['message']['content']

    print("DEBUG LLM OUTPUT:", content)  # <-- keep this for debugging

    # STEP 2: Try parsing tool call
    try:
        data = json.loads(content)

        if data.get("tool") == "get_weather":
            city = data["arguments"]["city"]

            # STEP 3: Call tool
            result = get_weather(city)

            # STEP 4: Send result back to LLM (THIS IS WHAT YOU MISSED)
            final_response = ollama.chat(
                model="llama3",
                messages=[
                    {"role": "system", "content": "Explain the weather in a user-friendly way."},
                    {"role": "user", "content": user_input},
                    {"role": "assistant", "content": f"Tool result: {result}"}
                ]
            )

            return final_response['message']['content']

    except Exception as e:
        pass

    return content


# ---- LOOP ----
if __name__ == "__main__":
    while True:
        user = input("You: ")
        if user.lower() in ["exit", "quit"]:
            break

        print("Agent:", run_agent(user))