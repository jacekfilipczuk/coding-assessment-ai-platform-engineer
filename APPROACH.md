## 📝 APPROACH.md: AI Platform Engineering Assessment

### 1. System Design and Architecture

The solution implements a **Retrieval-Augmented Generation (RAG)** architecture encapsulated within a **REST API**. This design separates the core intelligence (LLM processing) from the data retrieval steps (search/content fetching), resulting in a modular, context-aware, and scalable system.

#### Key Components:

| Component | Technology | Role |
| :--- | :--- | :--- |
| **API Layer** | **FastAPI** | Handles HTTP requests, ensures data validation using **Pydantic models**, and orchestrates the RAG workflow. |
| **Core RAG Logic** | **Python** | Contains the business logic for context retrieval, including search simulation and content fetching. |
| **LLM Interface** | **Google GenAI** (or equivalent) | Used for generating synthesized, conversational answers based on the retrieved context. |
| **Client** | **Python Script (`terminal_chat.py`)** | A minimal terminal interface that acts as the client, handling user input and managing basic conversation **state**. |

---

### 2. Handling Search and Content Retrieval

The system is designed to handle the two distinct interaction modes required by the prompt: **initial query** and **follow-up**.

#### A. Initial Query (Search Mode)

* **Trigger:** The client sends a request *without* a `follow_up_url` in the payload.
* **Action:** The `simulate_search` function in `rag_core.py` attempts to match the user's query against the predefined mock queries in `mock_data.json`.
* **RAG:** The resulting **search snippets** are bundled as context and sent to the LLM via `generate_answer(..., is_detailed=False)`.
* **Output:** The LLM provides a concise summary, and the API returns the list of source titles, URLs, and snippets.

#### B. Follow-up Query (Content Retrieval Mode)

* **Trigger:** The client detects a request for more detail (e.g., "Tell me more about source 1" or a specific URL) and includes that **URL** in the `follow_up_url` field of the payload.
* **Action:** The `/chat` endpoint checks for the `follow_up_url`. If present, it calls `fetch_content(url)`.
* **RAG:** The function retrieves the **full mock text** associated with that URL from the `mock_data.json` and sends it as context to the LLM via `generate_answer(..., is_detailed=True)`.
* **Output:** The LLM provides a detailed, policy-specific summary, prioritizing depth over breadth.

---

### 3. Implementation Details and Design Decisions

| Feature | Decision | Justification |
| :--- | :--- | :--- |
| **Framework** | **FastAPI** | Provides excellent performance, modern Python type-hinting integration (Pydantic), and automatic interactive documentation, making development fast and API clear. |
| **State Management** | **Client-Side** | To meet the "MVP" requirement, the conversational state is kept minimal. The client manages the most recent sources and passes the specific **`follow_up_url`** back to the API only when needed. The API remains **stateless** and only processes the current request and its provided context (the URL). |
| **Mock Data** | **Centralized JSON** | Simplifies the MVP, allowing easy simulation of both a search index (by query and snippet) and a content database (by URL and full text). |
| **LLM Prompting** | **Dual Prompting** | Two distinct prompt templates are used within `generate_answer`. One is tailored for synthesizing a **summary from snippets** (`is_detailed=False`), and the other is for generating a **detailed analysis from full text** (`is_detailed=True`), ensuring the LLM output matches the user's intent. |