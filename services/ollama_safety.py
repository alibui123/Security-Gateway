import json
import urllib.request


class OllamaClient:
    def __init__(self, model="llama3", host="http://localhost:11434", timeout=30):
        self.model = model
        self.host = host.rstrip("/")
        self.timeout = timeout

    def _extract_json(self, text: str):
        """Safely extract JSON from LLM response"""
        if not text:
            return {}

        text = text.strip()

        # Try direct parsing
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            pass

        # Try extracting JSON substring
        start = text.find("{")
        end = text.rfind("}")

        if start != -1 and end != -1 and end > start:
            try:
                return json.loads(text[start:end + 1])
            except json.JSONDecodeError:
                return {}

        return {}

    def generate(self, prompt: str, debug=False):
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0  # deterministic output
            }
        }

        req = urllib.request.Request(
            url=f"{self.host}/api/generate",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST"
        )

        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                body = json.loads(resp.read().decode("utf-8"))

            raw_response = body.get("response", "")

            if debug:
                print("\n--- RAW LLM RESPONSE ---")
                print(raw_response)
                print("------------------------")

            # Extract clean JSON
            parsed = self._extract_json(raw_response)

            return parsed

        except Exception as e:
            print(f"\n[Ollama ERROR]: {e}")
            return {}