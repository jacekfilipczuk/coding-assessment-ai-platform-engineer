from pydantic import BaseModel, Field
from typing import List, Optional

# --- Pydantic Models for API Data Structure ---

class Source(BaseModel):
    """Model for a search result source provided to the user."""
    title: str = Field(description="The title of the source document or article.")
    url: str = Field(description="The URL to the original source.")
    snippet: str = Field(description="The brief summary (snippet) used as context.")

class ChatRequest(BaseModel):
    """Model for the incoming user message."""
    user_message: str = Field(description="The user's question or follow-up query.")
    
    # Simple state management for follow-ups
    # This URL is expected to be passed back by the client if the user asks for details.
    follow_up_url: Optional[str] = Field(
        default=None,
        description="Optional URL from a previous response if the user requests more detail."
    )

class ChatResponse(BaseModel):
    """Model for the assistant's outgoing response."""
    answer: str = Field(description="The LLM-generated summary or answer.")
    sources: List[Source] = Field(description="The list of sources used to generate the answer.")
    
    # Metadata for the client to use in the next request
    context_used: str = Field(description="Indicates if 'Search Snippets' or 'Detailed Content' was used.")
    next_action_suggestion: str = Field(description="A suggestion for how the user can continue the conversation.")


# --- Data Structures (Pydantic models would be used here in a production setup) ---
class SearchResult:
    """A simple container for a search result."""
    def __init__(self, title: str, url: str, snippet: str):
        self.title = title
        self.url = url
        self.snippet = snippet

    def to_dict(self):
        return {"title": self.title, "url": self.url, "snippet": self.snippet}
