import os
import sys

import openai
from dotenv import load_dotenv

load_dotenv()  # reads INTERN_KEY from the project's .env

# The Intern Sandbox key may only use simple-chat-model (Act 1). Pass another model name to see
# the gateway block it:  python test_intern_key.py advanced-reasoning-model
MODEL = sys.argv[1] if len(sys.argv) > 1 else "simple-chat-model"

client = openai.OpenAI(
    api_key=os.environ["INTERN_KEY"],
    base_url="http://localhost:4000",
    max_retries=0,  # no hidden retries: show the first rejection immediately
)

try:
    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "user",
                "content": "Draft a polite email requesting a meeting",
            }
        ],
    )
    print("ACCEPTED")
    print(response.choices[0].message.content)
except openai.APIStatusError as e:
    # Blocked by the gateway: show the real status code and message
    print("REJECTED")
    print("Status code:", e.status_code)
    print("Message:", e.message)
