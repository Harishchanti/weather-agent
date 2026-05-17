from openai import OpenAI

client = OpenAI()

# ---- TOOL ----
def get_weather(city):
    # Mock response (replace with real API later)
    return {"city": city, "temp": 32, "condition": "Rainy"}


# ---- AGENT ----
def run_agent(user_input):
    response = client.chat.completions.create(
        model="gpt-5.3",
        messages=[
            {"role": "system", "content": "You are an assistant that can call tools when needed."},
            {"role": "user", "content": user_input}
        ],
        tools=[
            {
                "type": "function",
                "function": {
                    "name": "get_weather",
                    "description": "Get weather info",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "city": {"type": "string"}
                        },
                        "required": ["city"]
                    }
                }
            }
        ]
    )

    message = response.choices[0].message

    # ---- TOOL CALL HANDLING ----
    if message.tool_calls:
        tool_call = message.tool_calls[0]

        if tool_call.function.name == "get_weather":
            result = get_weather("Chennai")

            final_response = client.chat.completions.create(
                model="gpt-5.3",
                messages=[
                    {"role": "user", "content": user_input},
                    {"role": "tool", "content": str(result)}
                ]
            )

            return final_response.choices[0].message.content

    return message.content


# ---- RUN LOOP ----
if __name__ == "__main__":
    while True:
        user_input = input("You: ")
        if user_input.lower() in ["exit", "quit"]:
            break

        response = run_agent(user_input)
        print("Agent:", response)