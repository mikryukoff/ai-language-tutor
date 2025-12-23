import os
import json
import time
import re
import requests
from typing import Dict, List, Optional
from dotenv import load_dotenv

load_dotenv()


class HFSemanticAnalyzer:

    DEFAULT_MODELS: List[str] = [
        "google/gemma-2-9b-it",
        "Qwen/Qwen2.5-7B-Instruct",
    ]

    def __init__(
        self,
        api_token: Optional[str] = None,
        models: Optional[List[str]] = None,
        max_retries_per_model: int = 2,
    ):
        self.api_token = api_token or os.getenv("HF_API_TOKEN")
        self.models = models or self.DEFAULT_MODELS
        self.max_retries_per_model = max_retries_per_model

        self.api_url = "https://router.huggingface.co/v1/chat/completions"

        if not self.api_token:
            raise ValueError("HF_API_TOKEN not found")

        self.headers = {
            "Authorization": f"Bearer {self.api_token}",
            "Content-Type": "application/json",
        }

    # ========================= PUBLIC =========================

    def analyze_semantics(self, text: str) -> Dict:
        if not text or len(text.strip()) < 10:
            return {
                "status": "error",
                "message": "Text too short for analysis",
            }

        prompt = self._create_prompt(text)

        for model_id in self.models:
            print(f"\n🤖 Trying model: {model_id}")

            for attempt in range(self.max_retries_per_model):
                try:
                    print(f"🔍 Attempt {attempt + 1}/{self.max_retries_per_model}")

                    response = self._call_api(
                        prompt=prompt,
                        model_id=model_id,
                        attempt=attempt,
                    )

                    response.raise_for_status()

                    data = response.json()
                    content = self._extract_content(data)

                    if not content:
                        raise ValueError("Empty model response")

                    parsed = self._parse_response(content)
                    parsed["model"] = model_id

                    return parsed

                except requests.exceptions.Timeout:
                    wait = 2 ** attempt
                    print(f"⏱️ Timeout. Retrying in {wait}s...")
                    time.sleep(wait)

                except (requests.RequestException, ValueError, json.JSONDecodeError) as e:
                    print(f"⚠️ Model error: {e}")
                    break  # переходим к следующей модели

        return {
            "status": "error",
            "message": "All models failed",
        }

    # ========================= PROMPT =========================

    def _create_prompt(self, text: str) -> str:
        return f"""
Analyze the following text for semantic and logical issues.

Return ONLY valid JSON.
No explanations.
No markdown.

Text:
\"\"\"{text}\"\"\"

JSON format:
{{
  "overall_coherence_score": 1-10,
  "issues": [
    {{
      "type": "semantic | logic",
      "problem": "description of the issue",
      "example_fix": "how it could be improved"
    }}
  ],
  "summary": "brief assessment"
}}
"""

    # ========================= API =========================

    def _call_api(self, prompt: str, model_id: str, attempt: int):
        payload = {
            "model": model_id,
            "messages": [
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.1,
            "max_tokens": 400,
        }

        timeout = 20 + attempt * 10

        return requests.post(
            self.api_url,
            headers=self.headers,
            json=payload,
            timeout=timeout,
        )

    def _extract_content(self, response_json: Dict) -> str:
        try:
            return response_json["choices"][0]["message"]["content"]
        except (KeyError, IndexError):
            return ""

    # ========================= PARSING =========================

    def _parse_response(self, response_text: str) -> Dict:
        response_text = re.sub(
            r"<think>.*?</think>",
            "",
            response_text,
            flags=re.DOTALL,
        ).strip()

        start = response_text.find("{")
        end = response_text.rfind("}") + 1

        if start == -1 or end <= start:
            raise ValueError("JSON not found in model response")

        parsed = json.loads(response_text[start:end])
        parsed["status"] = "success"

        return parsed


# ========================= HELPERS =========================

def analyze_text(text: str) -> Dict:
    analyzer = HFSemanticAnalyzer()
    return analyzer.analyze_semantics(text)


# ========================= TEST =========================

if __name__ == "__main__":
    test_text = (
        "Artificial intelligence is transforming many industries. "
        "Machine learning helps analyze data. "
        "This technology is important for the future."
    )

    print("Testing semantic analyzer...\n")
    result = analyze_text(test_text)
    print(json.dumps(result, indent=2, ensure_ascii=False))
