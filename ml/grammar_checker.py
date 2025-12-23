import requests
import time
from typing import List, Dict

LT_API_URL = "https://api.languagetool.org/v2/check"
MAX_TEXT_LENGTH = 5000


def check_grammar(text: str, max_retries: int = 3) -> Dict:

    if not text or not text.strip():
        return {
            "status": "empty_text",
            "errors": []
        }

    text = text.strip()[:MAX_TEXT_LENGTH]

    payload = {
        "text": text,
        "language": "en-US"
    }

    session = requests.Session()

    for attempt in range(max_retries):
        try:
            print(f"Grammar check ({attempt + 1}/{max_retries})...")

            response = session.post(
                LT_API_URL,
                data=payload,
                timeout=10 + attempt * 5
            )
            response.raise_for_status()

            data = response.json()
            matches = data.get("matches", [])

            errors: List[Dict] = []

            for match in matches:
                offset = match.get("offset", 0)
                length = match.get("length", 0)

                errors.append({
                    "error": text[offset:offset + length],
                    "start": offset,
                    "end": offset + length,
                    "message": match.get("message", ""),
                    "suggestions": [
                        r["value"] for r in match.get("replacements", [])
                    ],
                    "rule_id": match.get("rule", {}).get("id"),
                    "category": match.get("rule", {}).get("category", {}).get("name"),
                })

            return {
                "status": "success",
                "errors": errors
            }

        except requests.exceptions.Timeout:
            wait = 2 ** attempt
            print(f"Timeout. Retrying in {wait}s...")
            time.sleep(wait)

        except requests.exceptions.RequestException as e:
            print(f"🌐 Network error: {e}")
            time.sleep(2)

        except Exception as e:
            return {
                "status": "error",
                "message": str(e),
                "errors": []
            }

    return {
        "status": "unavailable",
        "errors": []
    }