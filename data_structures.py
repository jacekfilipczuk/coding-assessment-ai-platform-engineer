# --- Data Structures (Pydantic models would be used here in a production setup) ---

class SearchResult:
    """A simple container for a search result."""
    def __init__(self, title: str, url: str, snippet: str):
        self.title = title
        self.url = url
        self.snippet = snippet

    def to_dict(self):
        return {"title": self.title, "url": self.url, "snippet": self.snippet}
