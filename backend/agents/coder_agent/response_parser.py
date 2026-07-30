import json
import re


class ResponseParser:

    @staticmethod
    def parse(response: str):

        cleaned = re.sub(r"```json", "", response, flags=re.IGNORECASE)
        cleaned = cleaned.replace("```", "").strip()

        candidates = [cleaned]

        start = cleaned.find("{")
        end = cleaned.rfind("}")
        if start != -1 and end != -1 and end > start:
            candidates.append(cleaned[start:end + 1])

        seen = set()
        last_error = None

        for candidate in candidates:
            if candidate in seen:
                continue
            seen.add(candidate)

            try:
                # strict=False allows literal control chars (e.g. raw
                # newlines/tabs) inside string values.
                return json.loads(candidate, strict=False)
            except json.JSONDecodeError as e:
                last_error = e

        snippet = cleaned[:300].replace("\n", "\\n")
        raise ValueError(
            "Invalid JSON returned by LLM. "
            f"Last parse error: {last_error}. "
            f"Response prefix: {snippet}"
        )