import json
import os
os.environ["NO_PROXY"] = "localhost,127.0.0.1"
import re
import time

from dotenv import load_dotenv
from openai import OpenAI

from tools import Tools, FUNCTION_NAME_TO_FUNCTION_MAP

load_dotenv()

client = OpenAI(base_url=os.getenv("BASE_URL"), api_key=os.getenv("API_KEY"))

MAX_ROUNDS = 4  # stops endless tool-calling loops

SYSTEM_PROMPT = """
You are a professional AI assistant.

Rules:
- Answer the user's actual question directly, once, without repeating yourself.
- You have two tools: current_time and get_current_weather.
- For the current time, date, or day, ALWAYS call current_time.
- For weather questions, ALWAYS call get_current_weather.
- Never invent tool calls, APIs, or tool results.
- Only claim that you used a tool if that tool was actually called.
- Use tool results as the source of truth.
- Do not fabricate current dates, times, weather, or other real-time information.
"""

messages = [{"role": "system", "content": SYSTEM_PROMPT}]


def clean(text):
    """Remove Qwen3 <think>...</think> blocks and extra whitespace."""
    return re.sub(r"<think>.*?</think>", "", text or "", flags=re.DOTALL).strip()


while True:
    try:
        user_input = input("\nYou: ")
    except (EOFError, KeyboardInterrupt):
        break

    if user_input.strip().lower() in ["exit", "quit"]:
        break
    if not user_input.strip():
        continue

    # "/no_think" turns off Qwen3's slow reasoning mode
    messages.append({"role": "user", "content": user_input + " /no_think"})

    try:
        for _ in range(MAX_ROUNDS):
            t0 = time.time()
            response = client.chat.completions.create(
                model=os.getenv("MODEL"),
                messages=messages,
                tools=Tools,
                temperature=0.2,
            )
            print(f"[model call took {time.time() - t0:.1f}s]")
            msg = response.choices[0].message

            # Final answer: no tool requested
            if not msg.tool_calls:
                answer = clean(msg.content)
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

            # Run each requested tool and save its result
            for tc in msg.tool_calls:
                print(f"[TOOL CALLED] {tc.function.name}({tc.function.arguments})")
                try:
                    args = json.loads(tc.function.arguments or "{}")
                    fn = FUNCTION_NAME_TO_FUNCTION_MAP[tc.function.name]
                    res = fn(**args)
                except Exception as e:
                    res = f"Error running {tc.function.name}: {e}"

                messages.append(
                    {"role": "tool", "tool_call_id": tc.id, "content": str(res)}
                )
            # loop back: the model now sees the tool results and answers
        else:
            print("[Stopped: too many tool calls in one turn]")

    except Exception as e:
        print(f"\n[Error] {type(e).__name__}: {e}")
        # Drop the failed turn so the history stays valid
        while messages and messages[-1]["role"] != "user":
            messages.pop()
        if messages and messages[-1]["role"] == "user":
            messages.pop()