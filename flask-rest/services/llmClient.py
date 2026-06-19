import json
import re

import requests

from config.settings import Config


class LlmClient:

    @staticmethod
    def _build_url(endpoint: str, path: str) -> str:
        return endpoint.rstrip("/") + path

    @staticmethod
    def _extract_text(data):
        if isinstance(data, str):
            return data
        if isinstance(data, dict):
            if "response" in data:
                return data["response"]
            if "error" in data:
                return data
            if "choices" in data and isinstance(data["choices"], list) and data["choices"]:
                choice = data["choices"][0]
                if isinstance(choice, dict):
                    if "message" in choice and isinstance(choice["message"], dict):
                        return choice["message"].get("content", "")
                    if "content" in choice:
                        content = choice["content"]
                        if isinstance(content, list):
                            return "".join(
                                item.get("text", "")
                                for item in content
                                if isinstance(item, dict)
                            )
                        if isinstance(content, str):
                            return content
                    return choice.get("text", "")
        return data

    @staticmethod
    def _parse_json_response(raw):
        if isinstance(raw, dict):
            if "error" in raw:
                return raw
            return raw

        if isinstance(raw, str):
            match = re.search(r"(\{(?:[^{}]|\{[^{}]*\})*\}|\[(?:[^\[\]]|\[[^\[\]]*\])*\])", raw, re.S)
            if match:
                try:
                    return json.loads(match.group(1))
                except Exception:
                    pass
            try:
                return json.loads(raw)
            except Exception:
                return {"response": raw.strip()}
        return raw

    @staticmethod
    def generate(
        endpoint: str,
        model: str,
        prompt: str,
        *,
        num_predict: int | None = None,
        timeout: int | None = None,
    ):
        timeout = timeout or Config.LLM_TIMEOUT
        num_predict = num_predict or Config.LLM_NUM_PREDICT

        payload = {
            "model": model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "num_predict": num_predict,
                "temperature": Config.LLM_TEMPERATURE,
                "top_p": 0.9,
            },
        }

        urls = [
            LlmClient._build_url(endpoint, "/api/generate"),
            LlmClient._build_url(endpoint, "/v1/completions"),
        ]

        last_error = None
        for url in urls:
            try:
                resp = requests.post(url, json=payload, timeout=timeout)
                if resp.status_code == 404:
                    continue
                if resp.status_code >= 400:
                    try:
                        err = resp.json()
                    except Exception:
                        err = {"error": resp.text[:300]}
                    return LlmClient._parse_json_response(err)

                try:
                    data = resp.json()
                except Exception:
                    return {"response": resp.text}

                raw = LlmClient._extract_text(data)
                return LlmClient._parse_json_response(raw)
            except requests.exceptions.Timeout:
                last_error = {"error": f"Tiempo de espera agotado ({timeout}s). El modelo tardó demasiado."}
            except Exception as exc:
                last_error = {"error": str(exc)}

        return last_error or {"error": "No se pudo conectar con el servidor LLM"}
