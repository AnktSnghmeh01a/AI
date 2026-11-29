import json
import os

from openai import OpenAI
from dotenv import load_dotenv
from tools import Tools, FUNCTION_NAME_TO_FUNCTION_MAP

load_dotenv()

client = OpenAI(base_url=os.getenv("BASE_URL"), api_key=os.getenv("API_KEY"))

messages = [
    {
        "role": "system",
        "content": """
You are a professional AI assistant.

Rules:
- Answer the user's actual question directly, once, without repeating yourself.
- You have tools. For the current time or date, ALWAYS call the tool.
- Never invent tool calls, APIs, or tool results.
- Only claim that you used a tool if that tool was actually called.
- Use tool results as the source of truth.
- Do not fabricate current dates, times, weather, or other real-time information.
""",
    }
]

while True:
    user_input = input("\nYou: ")
    if user_input.strip().lower() in ["exit", "quit"]:
        break
    if not user_input.strip():
        continue

    messages.append({"role": "user", "content": user_input})

    while True:
        response = client.chat.completions.create(
            model=os.getenv("MODEL"),
            messages=messages,
            tools=Tools,
            temperature=0.2,
        )
        msg = response.choices[0].message

        # Final answer
        if not msg.tool_calls:
            answer = (msg.content or "").strip()
            messages.append({"role": "assistant", "content": answer})
            print(answer)
            break

        # Model requested tools: save its request as a clean dict
        messages.append(
            {
                "role": "assistant",
                "content": "",
                "tool_calls": [
                    {
                        "id": tc.id,
                        "type": "function",
                        "function": {
                            "name": tc.function.name,
                            "arguments": tc.function.arguments or "{}",
                        },
                    }
                    for tc in msg.tool_calls
                ],
            }
        )

        # Run the tools and save their results
        for tc in msg.tool_calls:
            try:
                args = json.loads(tc.function.arguments or "{}")
                fn = FUNCTION_NAME_TO_FUNCTION_MAP[tc.function.name]
                res = fn(**args)
            except Exception as e:
                res = f"Error running {tc.function.name}: {e}"

            messages.append(
                {"role": "tool", "tool_call_id": tc.id, "content": str(res)}
            )
            
        # no extra API call here: the loop goes back up and the model
        # answers using the tool results

# nothing after the loops: all printing happens in the final-answer branch 