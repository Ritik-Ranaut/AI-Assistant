from __future__ import annotations

import json
import re
import urllib.error
import urllib.request

from .config import Settings


class AIClient:
    def __init__(self, settings: Settings):
        self.settings = settings

    def answer(self, prompt: str) -> str:
        provider = self.provider()
        if provider == "gemini":
            return self._gemini_answer(prompt)
        if provider == "openai":
            return self._openai_answer(prompt)
        return self._fallback_answer(prompt)

    def provider(self) -> str:
        if self.settings.gemini_api_key:
            return "gemini"
        if self.settings.openai_api_key and self._looks_like_openai_key(self.settings.openai_api_key):
            return "openai"
        if self.settings.openai_api_key:
            return "gemini"
        return "offline"

    def _openai_answer(self, prompt: str) -> str:
        if not self.settings.openai_api_key:
            return self._fallback_answer(prompt)

        if not self._looks_like_openai_key(self.settings.openai_api_key):
            return (
                self._fallback_answer(prompt)
                + "\n\nNote: the AI key in .env does not look like an OpenAI API key. "
                "Use a key that starts with sk- or sk-proj- for full online AI."
            )

        try:
            from openai import OpenAI
        except ImportError:
            return (
                "The OpenAI package is not installed yet. Run pip install -r requirements.txt.\n\n"
                + self._fallback_answer(prompt)
            )

        try:
            client = OpenAI(api_key=self.settings.openai_api_key)
            response = client.responses.create(
                model=self.settings.openai_model,
                input=[
                    {
                        "role": "system",
                        "content": "You are a concise desktop AI assistant. Answer clearly and practically.",
                    },
                    {"role": "user", "content": prompt},
                ],
            )
            return response.output_text.strip()
        except Exception as exc:
            return f"Online AI failed: {exc}\n\n{self._fallback_answer(prompt)}"

    def _gemini_answer(self, prompt: str) -> str:
        api_key = self.settings.gemini_api_key or self.settings.openai_api_key
        if not api_key:
            return self._fallback_answer(prompt)
        if not self._looks_like_gemini_key(api_key):
            return (
                "Gemini API key looks invalid. Create a fresh key in Google AI Studio and set "
                "GEMINI_API_KEY in .env. Desktop commands still work without an AI key.\n\n"
                + self._fallback_answer(prompt)
            )

        errors: list[str] = []
        for model in self._gemini_models():
            answer = self._gemini_answer_with_model(prompt, api_key, model)
            if answer.startswith("Gemini model failed:"):
                errors.append(answer)
                continue
            return answer

        details = "\n".join(errors[-2:])
        return f"Gemini AI failed for all configured models.\n{details}\n\n{self._fallback_answer(prompt)}"

    def _gemini_answer_with_model(self, prompt: str, api_key: str, model: str) -> str:
        try:
            from google import genai
        except ImportError:
            return self._gemini_answer_rest(prompt, api_key, model)

        try:
            client = genai.Client(api_key=api_key)
            interaction = client.interactions.create(
                model=model,
                input=(
                    "You are a concise desktop AI assistant. Answer clearly and practically.\n\n"
                    f"User: {prompt}"
                ),
            )
            return interaction.output_text.strip()
        except Exception as exc:
            rest_answer = self._gemini_answer_rest(prompt, api_key, model)
            if not rest_answer.startswith(("Gemini API rejected", "Gemini API request failed", "Gemini returned")):
                return rest_answer
            return f"Gemini model failed: {model}\nSDK: {exc}\nREST: {rest_answer}"

    def _gemini_answer_rest(self, prompt: str, api_key: str, model: str) -> str:
        url = "https://generativelanguage.googleapis.com/v1beta/interactions"
        payload = {
            "model": model,
            "input": (
                "You are a concise desktop AI assistant. Answer clearly and practically.\n\n"
                f"User: {prompt}"
            ),
        }
        request = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "x-goog-api-key": api_key,
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                data = json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            details = exc.read().decode("utf-8", errors="ignore")
            return f"Gemini API rejected the request: {exc.code} {details}\n\n{self._fallback_answer(prompt)}"
        except OSError as exc:
            return f"Gemini API request failed: {exc}\n\n{self._fallback_answer(prompt)}"

        output_text = self._extract_gemini_text(data)
        if output_text:
            return output_text
        return f"Gemini returned an unexpected response.\n\n{self._fallback_answer(prompt)}"

    def _gemini_models(self) -> list[str]:
        models = [self.settings.gemini_model]
        models.extend(
            model.strip()
            for model in self.settings.gemini_fallback_models.split(",")
            if model.strip()
        )
        unique: list[str] = []
        for model in models:
            if model not in unique:
                unique.append(model)
        return unique

    def _extract_gemini_text(self, data: dict[str, object]) -> str:
        output_text = data.get("output_text")
        if isinstance(output_text, str) and output_text.strip():
            return output_text.strip()

        parts: list[str] = []
        for step in data.get("steps", []):
            if not isinstance(step, dict) or step.get("type") != "model_output":
                continue
            for item in step.get("content", []):
                if isinstance(item, dict) and isinstance(item.get("text"), str):
                    parts.append(item["text"])
        return "\n".join(parts).strip()

    def summarize_research(self, topic: str, snippets: list[str]) -> str:
        if not snippets:
            return f"I could not find useful web results for {topic}."
        joined = "\n".join(f"- {snippet}" for snippet in snippets[:6])
        if any(snippet.startswith(("Web research needs", "Web research failed")) for snippet in snippets):
            return f"{joined}\n\n{self._fallback_answer(topic)}"
        if self.provider() == "offline":
            return f"Here is what I found about {topic}:\n{joined}"
        return self.answer(f"Summarize these web findings about {topic}:\n{joined}")

    def _fallback_answer(self, prompt: str) -> str:
        normalized = re.sub(r"[^a-z0-9\s-]", "", prompt.lower()).strip()
        knowledge = {
            "generative ai": (
                "Generative AI is AI that creates new content such as text, images, audio, code, or video. "
                "It learns patterns from training data and uses those patterns to generate useful new outputs."
            ),
            "artificial intelligence": (
                "Artificial Intelligence is the field of building computer systems that can perform tasks "
                "that usually need human intelligence, such as understanding language, recognizing patterns, "
                "planning, and making decisions."
            ),
            "machine learning": (
                "Machine learning is a branch of AI where systems learn patterns from data instead of being "
                "programmed with every rule manually. It is used for prediction, classification, recommendation, and automation."
            ),
            "retrieval augmented generation": (
                "Retrieval-Augmented Generation, or RAG, combines search with an AI model. The system first retrieves "
                "relevant documents, then uses them as context to produce a more grounded answer."
            ),
            "rag": (
                "RAG means Retrieval-Augmented Generation. It improves AI answers by fetching relevant information "
                "before generating a response."
            ),
            "mern": (
                "MERN is a JavaScript web stack: MongoDB, Express, React, and Node.js. It is commonly used to build "
                "full-stack web apps with one main language across frontend and backend."
            ),
        }
        for key, answer in knowledge.items():
            if key in normalized:
                return answer

        if normalized.startswith(("what is", "tell me about", "explain")):
            topic = re.sub(r"^(what is|tell me about|explain)\s+", "", normalized).strip()
            return (
                f"I can explain {topic}, but full AI answers need a working Gemini or OpenAI setup. "
                "For now, try a more specific command like research "
                f"{topic}, or add a valid GEMINI_API_KEY in .env."
            )

        return (
            "I can handle laptop commands, memory, browser search, and basic offline answers. "
            "For full AI chat, add a valid Gemini or OpenAI key in .env and install requirements.txt."
        )

    def _looks_like_openai_key(self, key: str) -> bool:
        return key.startswith(("sk-", "sk-proj-"))

    def _looks_like_gemini_key(self, key: str) -> bool:
        return key.startswith("AIza")
