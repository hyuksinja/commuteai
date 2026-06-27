from app.core.config import settings
from openai import OpenAI


# This file is intentionally small: it isolates the LLM completion call.


def complete_prompt(prompt: str) -> str:
    client = OpenAI(api_key=settings.OPENAI_API_KEY)
    response = client.chat.completions.create(
        model=settings.OPENAI_LLM_MODEL,
        messages=[
            {"role": "system", "content": "You are a helpful assistant for CommuteAI."},
            {"role": "user", "content": prompt},
        ],
        temperature=0.2,
        max_tokens=400,
    )
    return response.choices[0].message.content.strip()
