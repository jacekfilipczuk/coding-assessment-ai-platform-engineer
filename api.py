# api.py

import uvicorn
import os
from fastapi import FastAPI
from pydantic import BaseModel, Field
from typing import List, Optional

# Import core RAG functions and data structures
from rag_core import simulate_search, fetch_content, generate_answer, SearchResult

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

# --- FastAPI Setup ---
app = FastAPI(
    title="AI Corporate Training Assistant",
    description="A RAG-powered API to answer employee questions on industry trends."
)

# api.py (cont.)

@app.post("/chat", response_model=ChatResponse)
async def chat_handler(request: ChatRequest):
    """
    Handles user queries, performing either a search or a detailed content fetch.
    """
    user_message = request.user_message
    follow_up_url = request.follow_up_url

    # --- 1. Follow-up Query Logic (Detailed Content Retrieval) ---
    if follow_up_url:
        # User is asking for more detail on a specific source
        
        # 1. Fetch full mock content
        full_content = fetch_content(follow_up_url)
        
        if "Could not fetch detailed content" in full_content:
            # Handle case where mock data doesn't have the full article
            return ChatResponse(
                answer=f"I found the source, but I do not have the full content for {follow_up_url}. Please try another source.",
                sources=[Source(title="N/A", url=follow_up_url, snippet=user_message)],
                context_used="Error/Fallback",
                next_action_suggestion="Please provide a new question or a different URL."
            )
            
        # 2. Generate answer using full content
        llm_answer = generate_answer(
            query=user_message,
            context_objects=full_content, # Pass the single content string
            is_detailed=True
        )

        # 3. Construct response
        response_sources = [Source(title="Detailed Article", url=follow_up_url, snippet="Full content was fetched and analyzed.")]
        
        return ChatResponse(
            answer=llm_answer,
            sources=response_sources,
            context_used="Detailed Content",
            next_action_suggestion="You can ask a follow-up question about this specific content, or start a new topic."
        )

    # --- 2. Initial Query Logic (Search and Snippet Synthesis) ---
    else:
        # User is asking a new question, requiring a search
        
        # 1. Simulate Search
        search_results: List[SearchResult] = simulate_search(user_message)

        if not search_results:
            return ChatResponse(
                answer="I couldn't find any relevant industry trends or regulations matching your query.",
                sources=[],
                context_used="None",
                next_action_suggestion="Try rephrasing your question or asking about a different topic."
            )

        # 2. Generate answer using search snippets
        llm_answer = generate_answer(
            query=user_message,
            context_objects=search_results, # Pass the list of SearchResult objects
            is_detailed=False
        )

        # 3. Construct response
        response_sources = [
            Source(title=r.title, url=r.url, snippet=r.snippet)
            for r in search_results
        ]
        
        return ChatResponse(
            answer=llm_answer,
            sources=response_sources,
            context_used="Search Snippets",
            next_action_suggestion=f"To get details on any source, ask 'Tell me more about [Source URL or Title]'. For example: 'Tell me more about {search_results[0].url}'"
        )

# --- 3. Running the API (for development) ---

if __name__ == "__main__":
    # Ensure this only runs if the script is executed directly
    # Use environment variable to set port if necessary, otherwise default to 8000
    port = int(os.getenv("PORT", 8000))
    print(f"Starting FastAPI server on http://127.0.0.1:{port}")
    uvicorn.run("api:app", host="127.0.0.1", port=port, reload=True)