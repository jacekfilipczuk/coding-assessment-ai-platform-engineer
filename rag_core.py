import json
import os
from typing import List, Dict, Any, Optional, Union
from config import MOCK_DATA_PATH
from data_structures import SearchResult
from dotenv import load_dotenv
from fuzzywuzzy import fuzz
from google import genai
from google.genai.errors import APIError
import logging

# Load environment variables
load_dotenv()
# Configure the logger for this module
logger = logging.getLogger(__name__) # Uses 'rag_core' as the logger name
logger.setLevel(logging.DEBUG) # Sets the default level for this module to DEBUG

# --- Mock Data Loading ---

mock_data: Dict[str, Any] = {}

try:
    with open(MOCK_DATA_PATH, 'r') as f:
        mock_data = json.load(f)
except FileNotFoundError:
    logger.error(f"Error: {MOCK_DATA_PATH} not found. Please ensure it is in the project root.")
    # Exit or raise error in production code

# Global variables for mock data access
MOCK_SEARCH_RESULTS = mock_data.get("mock_search_results", [])
MOCK_FULL_CONTENT = mock_data.get("mock_full_content", {})

# LLM Configuration Placeholder
LLM_API_KEY = os.getenv("GEMINI_API_KEY") # Use the key you set in .env
LLM_MODEL = "gemini-2.5-flash"


def simulate_search(query: str) -> List[SearchResult]:
    """
    Simulates a search engine query by using fuzzy matching (WRatio) to find 
    the best corresponding mock query in mock_data.json.
    """
    logger.info(f"Simulating search for query: {query}")
    fuzzy_threshold = 70  # Minimum score to consider a match valid
    if not MOCK_SEARCH_RESULTS:
        return []
        
    query_lower = query.lower()
    
    # Extract all the mock queries to search against
    mock_queries = [block['query'] for block in MOCK_SEARCH_RESULTS]
    
    # Use fuzzywuzzy's process.extractOne, which internally uses WRatio by default,
    # to find the best match between the user query and the list of mock queries.
    # We apply a score_cutoff to ensure a decent match is found.
    best_match = None
    best_score = 0
    
    # Iterate through all available mock queries to find the best match
    for mock_q in mock_queries:
        # WRatio is generally robust for different lengths and noise
        score = fuzz.WRatio(query_lower, mock_q.lower())
        
        if score > best_score:
            best_score = score
            best_match = mock_q

    # Check if the best match score exceeds the threshold
    if best_score < fuzzy_threshold:
        logger.debug(f"No mock query matched '{query}' above the threshold ({fuzzy_threshold}). Highest score: {best_score}.")
        return []

    # Find the results block corresponding to the best matched query
    for result_block in MOCK_SEARCH_RESULTS:
        if result_block['query'] == best_match:
            logger.debug(f"Matched query '{query}' to mock query '{best_match}' with score {best_score}.")
            results = [SearchResult(**r) for r in result_block['results']]
            return results
    
    return [] # Should not happen if logic is correct, but safe fallback


def fetch_content(url: str) -> Optional[str]:
    """
    Simulates fetching the full text content of a URL from the mock data.
    In a real system, this would involve a web scraping library (like BeautifulSoup) 
    and handling network requests.
    """
    logger.info(f"Simulating content fetch for URL: {url}")
    # Look up the full content using the URL as the key
    content = MOCK_FULL_CONTENT.get(url)
    
    if content:
        return content
    else:
        # For URLs not explicitly in mock_full_content, return a generic message
        logger.debug(f"Could not fetch detailed content for URL: {url}. (Simulated content not available for this source.)")
        return None
    

# Initialize the LLM client
if LLM_API_KEY:
    LLM_CLIENT = genai.Client(api_key=LLM_API_KEY)
else:
    logger.warning("Warning: LLM API key not found. LLM calls will fail.")
    LLM_CLIENT = None

def build_prompt_with_context(query: str, context: str, is_detailed: bool) -> str:
    """Constructs the prompt sent to the LLM."""
    logger.info(f"Building prompt for query: {query} with is_detailed={is_detailed}")
    if is_detailed:
        instruction = (
            "You are an expert AI assistant for corporate training professionals. "
            "Based *only* on the DETAILED content provided below, summarize the information "
            "to answer the user's request. Focus on specific policy names, requirements, and impact."
        )
    else:
        instruction = (
            "You are an expert AI assistant for corporate training professionals. "
            "Based *only* on the search snippets provided below, synthesize a concise "
            "answer to the user's question about industry trends. Prioritize key findings "
            "and technologies. Conclude by suggesting the user can ask for more details on any source."
        )

    return f"""
    {instruction}

    ---
    USER QUERY: {query}
    ---
    CONTEXT:
    {context}
    ---
    
    ASSISTANT RESPONSE:
    """

def generate_answer(query: str, context_objects: Union[List[SearchResult], str], is_detailed: bool = False) -> str:
    """
    Sends the user query and retrieved context to the LLM for RAG.
    """
    logger.info(f"Generating answer for query: {query} with is_detailed={is_detailed}")
    if not LLM_CLIENT:
        return "LLM service is not configured. Please check your .env file."

    # 1. Format Context
    if is_detailed:
        # Context is a single string of full content
        context_str = context_objects
    else:
        # Context is a list of SearchResult objects (snippets)
        context_str = "\n".join([
            f"Source {i+1} ({result.url}): {result.snippet}"
            for i, result in enumerate(context_objects)
        ])

    # 2. Build Prompt
    full_prompt = build_prompt_with_context(query, context_str, is_detailed)

    # 3. Call LLM
    try:
        response = LLM_CLIENT.models.generate_content(
            model=LLM_MODEL,
            contents=[full_prompt],
            config={"temperature": 0.2}
        )
        return response.text
    except APIError as e:
        return f"An LLM API Error occurred: {e}"
    except Exception as e:
        return f"An unexpected error occurred during LLM generation: {e}"