# llm_client.py

import os
from openai import OpenAI

class LLMClient:
    def __init__(self, model="gpt-4o-mini", temperature=0.7):
        # Automatically picks up OPENAI_API_KEY from environment variables
        self.client = OpenAI()
        self.model = model
        self.temperature = temperature

    def generate_response(self, messages):
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=self.temperature
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"Error: {e}"