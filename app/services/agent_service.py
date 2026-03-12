import json
from openai import OpenAI
from app.core.config import settings
from app.services.agent_prompt import SYSTEM_PROMPT

client = OpenAI(api_key=settings.OPENAI_API_KEY)

def agent_decide(prompt: str) -> dict:
    response = client.chat.completions.create(
        model="gpt-4.1-nano",
        temperature=0,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt}
        ]
    )

    content = response.choices[0].message.content.strip()
    print("AI ACTION RAW:", content)

    return json.loads(content)