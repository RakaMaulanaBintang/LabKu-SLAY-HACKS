"""Test your API key without starting the app:   python scripts/check_ai.py
Prints which provider, endpoint and model work. The key itself is never printed."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from dotenv import load_dotenv

load_dotenv()
from labku import llm  # noqa: E402

p = llm.provider()
if not p:
    print("No key found. Put GEMINI_API_KEY=... (or ANTHROPIC_API_KEY=...) in the .env file next to run.py.")
    sys.exit(1)
print(f"Provider: {p}")
try:
    reply = llm.complete_text("Answer with one short word.", [{"role": "user", "content": "Say: ok"}], max_tokens=20)
except Exception as e:  # noqa: BLE001
    print("FAILED:", e)
    msg = str(e)
    if "401" in msg or "403" in msg:
        print("Hint: the key was rejected. Check that it is copied completely, that the Generative Language API is enabled for its project,")
        print("      or create a new key at https://aistudio.google.com/apikey. You can also force an endpoint: GEMINI_ENDPOINT=studio or vertex.")
    elif "404" in msg:
        print("Hint: the model name was not found. Set GEMINI_MODEL to a model listed at https://ai.google.dev/gemini-api/docs/models")
    elif "429" in msg:
        print("Hint: quota/rate limit reached. Wait a minute or check your plan.")
    sys.exit(2)
print(f"OK. Model: {llm.get_model()}" + (f" | endpoint: {llm._state['endpoint']}" if p == "gemini" else ""))
print("Reply:", reply.strip()[:60])
