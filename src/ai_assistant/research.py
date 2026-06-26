from __future__ import annotations

import re
import urllib.parse
import urllib.request

from .ai import AIClient


class ResearchAgent:
    def __init__(self, ai_client: AIClient):
        self.ai_client = ai_client

    def research(self, topic: str) -> str:
        snippets = self._duckduckgo_snippets(topic)
        return self.ai_client.summarize_research(topic, snippets)

    def _duckduckgo_snippets(self, topic: str) -> list[str]:
        try:
            import requests
            from bs4 import BeautifulSoup
        except ImportError:
            return self._stdlib_search_snippets(topic)

        url = "https://duckduckgo.com/html/?q=" + urllib.parse.quote_plus(topic)
        try:
            response = requests.get(
                url,
                headers={"User-Agent": "Mozilla/5.0"},
                timeout=10,
            )
            response.raise_for_status()
        except requests.RequestException as exc:
            return [f"Web research failed: {exc}"]

        soup = BeautifulSoup(response.text, "html.parser")
        snippets: list[str] = []
        for result in soup.select(".result")[:6]:
            title = result.select_one(".result__title")
            body = result.select_one(".result__snippet")
            text = " ".join(
                part.get_text(" ", strip=True)
                for part in (title, body)
                if part is not None
            )
            text = re.sub(r"\s+", " ", text).strip()
            if text:
                snippets.append(text)
        return snippets

    def _stdlib_search_snippets(self, topic: str) -> list[str]:
        url = "https://duckduckgo.com/html/?q=" + urllib.parse.quote_plus(topic)
        request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        try:
            with urllib.request.urlopen(request, timeout=10) as response:
                html = response.read().decode("utf-8", errors="ignore")
        except OSError as exc:
            return [f"Web research failed: {exc}"]

        raw_results = re.findall(r'<a[^>]+class="result__a"[^>]*>(.*?)</a>', html, flags=re.I | re.S)
        raw_snippets = re.findall(r'<a[^>]+class="result__snippet"[^>]*>(.*?)</a>', html, flags=re.I | re.S)
        snippets: list[str] = []
        for title, body in zip(raw_results[:6], raw_snippets[:6]):
            text = self._strip_html(f"{title}. {body}")
            if text:
                snippets.append(text)
        return snippets

    def _strip_html(self, value: str) -> str:
        value = re.sub(r"<[^>]+>", " ", value)
        value = value.replace("&amp;", "&").replace("&quot;", '"').replace("&#x27;", "'")
        return re.sub(r"\s+", " ", value).strip()
