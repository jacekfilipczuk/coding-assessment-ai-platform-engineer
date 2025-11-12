## 🚀 Instructions to Run the AI Assistant Solution

These instructions guide you through setting up the required environment, configuring the API key, starting the backend server, and launching the terminal chat interface.

### Prerequisites

You must have **Python 3.8+** and **`pip`** installed on your system.

### Step 1: Project Setup

1.  **Clone the Repository (or ensure all files are in one directory):**
    Make sure the following core files are in your project root:
    * `api.py` (FastAPI backend)
    * `rag_core.py` (Core RAG logic)
    * `terminal_chat.py` (Terminal client)
    * `mock_data.json` (Mock data)
    * `requirements.txt` (Dependencies)
    * `.env` (Environment variables)

2.  **Create and Activate a Virtual Environment:**

    ```bash
    # Create the environment
    python -m venv venv

    # Activate the environment (Linux/macOS)
    source venv/bin/activate

    # Activate the environment (Windows)
    # .\venv\Scripts\activate
    ```

3.  **Install Dependencies:**

    ```bash
    pip install -r requirements.txt
    ```

### Step 2: Configure API Key

1.  **Edit the `.env` file** in your project root.
2.  Replace `"YOUR_API_KEY"` with your actual **Google Gemini API Key**.

    ```dotenv
    # .env
    GEMINI_API_KEY="YOUR_API_KEY"
    ```

### Step 3: Run the API Server (Terminal 1)

The API must be running before the client can connect.

1.  **Open your first terminal window** and ensure your virtual environment is active.
2.  **Start the FastAPI server** using `uvicorn`:

    ```bash
    python api.py
    ```

3.  Wait for the confirmation message (e.g., `Uvicorn running on http://127.0.0.1:8000`). **Keep this terminal window running.**

### Step 4: Run the Terminal Chat Client (Terminal 2)

This script is your interface to the AI assistant.

1.  **Open a second terminal window** and ensure your virtual environment is active.
2.  **Start the client script:**

    ```bash
    python terminal_chat.py
    ```

### Step 5: Interacting with the Assistant

You can now interact with the assistant in the client terminal (Terminal 2).

#### Interaction Flow Example:

| Action | User Input | Assistant Response |
| :--- | :--- | :--- |
| **Initial Query** | `What's new in AI regulations?` | Provides a synthesized summary from search snippets, listing Sources **[1]**, **[2]**, etc. |
| **Follow-up** | `Tell me more about source 1` | Fetches the full mock content for Source 1's URL and provides a detailed answer based on that content. |
| **New Topic** | `Future of soft skills training` | Clears the previous follow-up state and performs a new search. |
| **End Session**| `quit` or `exit` | Ends the client session. |

**Note:** If you stop the API server (Terminal 1), the client (Terminal 2) will fail with a connection error.