import os
import json
from dotenv import load_dotenv
from openai import OpenAI, APIStatusError

load_dotenv()

client = OpenAI(
    api_key=os.getenv("OPENROUTER_API_KEY"),
    base_url="https://openrouter.ai/api/v1",
)

try:
    response = client.chat.completions.create(
        model="anthropic/claude-opus-4-8",
        messages=[{"role": "user", "content": "Say hello."}],
        max_tokens=256,
    )
    print("SUCCESS:")
    print(response.choices[0].message.content)
except APIStatusError as e:
    print(f"HTTP {e.status_code}")
    print(json.dumps(e.body, indent=2))
except Exception as e:
    print(f"ERROR: {type(e).__name__}: {e}")
