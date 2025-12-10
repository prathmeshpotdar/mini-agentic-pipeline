# Reasoner: call LLM with prompt template (versioned)
from openai import OpenAI
import time, os
from src.utils import time_ms

class Reasoner:
    def __init__(self, client: OpenAI, model="gpt-4o-mini", prompt_path="prompts/reasoner_v1.txt", temperature=0.0):
        self.client = client
        self.model = model
        self.prompt_path = prompt_path
        self.temperature = temperature

    def load_prompt(self):
        with open(self.prompt_path, encoding="utf-8") as f:
            return f.read()

    def decide(self, query: str, retrieved_context: list, step_trace: list):
        start = time_ms()/1000.0
        prompt = self.load_prompt()
        # simple templating
        context_text = "\n\n".join([f"Source {i+1} snippet: {r['snippet']}" for i,r in enumerate(retrieved_context)])
        filled = prompt.replace("<<USER_QUERY>>", query).replace("<<RETRIEVED_CONTEXT>>", context_text)
        # call LLM
        resp = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role":"system","content":"You are an agentic reasoner that decides whether to call the CSV tool or answer using KB."},
                {"role":"user","content":filled}
            ],
            temperature=self.temperature,
            max_tokens=600
        )
        end = time_ms()/1000.0
        text = resp.choices[0].message.content

        return {"decision": text, "latency_s": end-start}
