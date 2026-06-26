from __future__ import annotations

import urllib.parse
import webbrowser


class BrowserController:
    def open_website(self, url: str) -> str:
        webbrowser.open(url)
        return f"Opening {url}."

    def search(self, query: str) -> str:
        url = "https://www.google.com/search?q=" + urllib.parse.quote_plus(query)
        webbrowser.open(url)
        return f"Searching the web for {query}."

