# GCG_Print_Bot Final Report

## 1. Project Summary
GCG_Print_Bot is an AI-driven support assistant for GCG Enterprise Solutions. It answers business and technical queries about GCG products and services using a locally built semantic knowledge base extracted from the official GCG website. The system supports both a Streamlit chat interface and a WhatsApp bot.

## 2. Project Purpose
- Answer business queries about GCG services with grounded responses.
- Provide a conversational interface for website visitors and WhatsApp users.
- Build a local semantic knowledge base from GCG website content.
- Prevent the assistant from incorrectly offering print-shop services.

## 3. Tech Stack
### Python
- Primary implementation language for the entire project.
- Runs the ingestion, web app, webhook, and AI pipeline code.
- Works with Python packages like LangChain, Chroma, Flask, Streamlit, and Twilio.
- Enables fast development because most AI and NLP libraries are Python-native.

### Streamlit (`app.py`)
- Creates a web-based chat interface with minimal code.
- Renders chat messages, input boxes, and session state automatically.
- Works by serving a live Python script in the browser, so the user interacts directly with the Python app.
- Suitable because it eliminates frontend framework work and supports rapid prototyping.

### Flask (`whatsapp_bot.py`)
- A lightweight Python web framework for handling HTTP requests.
- Exposes a `/whatsapp` endpoint that receives Twilio webhook POSTs.
- Processes incoming form data and returns TwiML XML responses.
- Suitable for webhook-driven services and simple API endpoints.

### Twilio WhatsApp Integration
- Provides the messaging channel between WhatsApp and the Flask server.
- Receives user messages and sends bot replies using Twilio’s webhook model.
- Works by forwarding WhatsApp messages as HTTP POST requests to the Flask app.
- Suitable because it avoids building a WhatsApp protocol implementation from scratch.

### Chroma DB (`chroma_db/`)
- A local vector database for storing semantic embeddings.
- Converts text chunks into vectors and performs similarity search.
- Works by indexing embeddings on disk and returning nearest neighbors for a query vector.
- Suitable because it is easy to host locally and integrates directly with LangChain retrievers.

### LangChain
- Orchestrates the retrieval-augmented generation (RAG) workflow.
- Connects the vector retriever, prompt templates, LLM, and memory components.
- Works by taking a user query, retrieving relevant documents, and then generating a final answer.
- Suitable because it simplifies pipeline construction and makes the assistant easier to extend.

### HuggingFace Embeddings (`BAAI/bge-m3`)
- Produces semantic vector representations for text.
- Converts document chunks and queries into an embedding space where similar meaning is close together.
- Works by encoding text into high-dimensional numerical vectors used by Chroma.
- Suitable because it supports meaningful semantic retrieval for website content.

### Groq LLM (`langchain_groq.ChatGroq`)
- Generates natural language responses from prompt and context.
- Works by accepting a carefully designed system prompt and retrieved text, then returning an answer.
- Suitable because it is the configured LLM provider and integrates with LangChain.

### BeautifulSoup + requests (`ingest.py`)
- `requests` fetches web pages from GCG URLs.
- `BeautifulSoup` parses HTML and extracts meaningful text.
- Works by loading HTML, removing noise elements, and cleaning the page’s main content.
- Suitable because it provides reliable, customizable web scraping for the knowledge base.

### python-dotenv
- Loads environment variables from `.env` files into the Python process.
- Works by reading key-value configuration values for API keys and secrets.
- Suitable because it keeps sensitive data out of source code and makes configuration easier.

### Docker (`Dockerfile`)
- Packages the project, dependencies, and runtime into a container image.
- Works by building an isolated environment that can run consistently on different machines.
- Suitable because it ensures the app runs the same way in development and deployment.

## 4. Project Components
- `app.py`
  - Implements the Streamlit chat interface.
  - Creates the embedded retrieval chain and memory.
  - Handles user messages and business intent filtering.

- `whatsapp_bot.py`
  - Implements the Flask webhook for WhatsApp.
  - Uses Twilio to receive and send messages.
  - Maintains per-user memory and reuses the same retrieval logic.

- `ingest.py`
  - Scrapes GCG website URLs.
  - Cleans HTML, chunks text, and embeds content.
  - Persists embeddings to Chroma DB.

- `requirements.txt`
  - Lists the dependencies needed to run the project.

- `Dockerfile`
  - Builds the container image.
  - Installs system build tools and Python libraries.
  - Pre-downloads the `BAAI/bge-m3` model.
  - Runs `whatsapp_bot.py` by default.

- `chroma_db/`
  - Stores the vector database and persisted embeddings.

- `data/`
  - Project data directory for future use.

## 5. How the System Works
### Knowledge Ingestion
1. `ingest.py` loads a fixed list of GCG webpage URLs.
2. Each URL is fetched using `requests`.
3. `BeautifulSoup` parses the HTML and extracts main page content.
4. Noise elements such as headers, footers, scripts, and style tags are removed.
5. The clean text is split into chunks using `RecursiveCharacterTextSplitter`.
6. The text chunks are embedded with `HuggingFaceEmbeddings`.
7. The embeddings are saved to Chroma DB at `./chroma_db`.

### User Query Processing
1. User enters a query via Streamlit or sends a message on WhatsApp.
2. The system lowercases and inspects the query.
3. If the query matches print-shop keywords, it returns a safe fallback.
4. Otherwise, the query is sent to Chroma for retrieval.
5. Chroma returns the most relevant document chunks.
6. The chunks are combined with a custom prompt template.
7. The Groq LLM generates the final answer.
8. The answer is sent back to the user.

## 6. Backend Processing Steps
- Query classification: checks for unsafe print-shop intent.
- Retrieval: searches the local Chroma vector store for relevant text.
- Prompting: uses a business-specific prompt template with identity rules.
- Generation: uses Groq LLM to produce a grounded answer.
- Memory: stores recent conversation history for follow-up questions.
- Response: returns text to the Streamlit app or WhatsApp client.

## 7. Why the Stack Makes the Project Better
- Python enables quick AI integration and web app development.
- Streamlit removes the need for a custom frontend and makes the demo interactive.
- Flask is lightweight and perfect for webhook endpoints.
- Twilio provides a simple path to WhatsApp users without custom protocol handling.
- Chroma provides local semantic search without external DB dependencies.
- LangChain standardizes RAG and memory, reducing bespoke engineering.
- HuggingFace embeddings are reliable for document retrieval.
- Groq LLM generates business-safe responses from retrieved context.
- Docker ensures the same environment across development and deployment.

## 8. Why the Stack Is Suitable
- The project is AI-heavy, and Python is the industry standard for these workflows.
- A Streamlit UI is ideal for a proof-of-concept conversational assistant.
- Flask suits webhook-driven message handling with minimal overhead.
- Chroma is lightweight and easy to manage on disk.
- LangChain’s abstractions simplify prompt chaining, retrieval, and memory.
- Local embedding storage suits small to medium knowledge bases like this one.
- Docker is appropriate for packaging the exact runtime required.

## 9. Detailed Project Flowcharts
### 1) Overall Flow
```mermaid
flowchart TD
    U[User Input] -->|Web Chat| WS[Streamlit App]
    U -->|WhatsApp| WH[WhatsApp Webhook]
    WS --> Q[Query Preprocessing]
    WH --> Q[Query Preprocessing]
    Q --> C{Print-shop intent?}
    C -->|Yes| F[Send fallback response]
    C -->|No| R[Retrieve from Chroma DB]
    R --> P[Build prompt with retrieved context]
    P --> L[Generate answer with Groq LLM]
    L --> O[Send response back to user]
```

### 2) Ingestion Flow
```mermaid
flowchart LR
    A[Start ingest.py] --> B[Load URL list]
    B --> C[Fetch HTML pages]
    C --> D[Parse HTML with BeautifulSoup]
    D --> E[Remove noise and extract text]
    E --> F[Chunk text into documents]
    F --> G[Compute embeddings]
    G --> H[Persist embeddings to Chroma DB]
    H --> I[Knowledge base ready]
```

### 3) Runtime Query Flow
```mermaid
flowchart TD
    Q[Incoming user query] --> L[Lowercase + keyword scan]
    L --> M{Print-shop keywords found?}
    M -->|Yes| S[Return strict fallback message]
    M -->|No| V[Query Chroma vector store]
    V --> T[Fetch top document chunks]
    T --> R[Append chunks to prompt]
    R --> G[Call Groq LLM]
    G --> A[Return generated answer]
```

## 10. Future Improvements
### 10.1 Add a dashboard for order management and analytics
- Build an admin interface using Streamlit or a separate Flask/React dashboard.
- Display recent queries, response logs, conversation history, and retrieval hits.
- Add a table view for document chunks, metadata, and Chroma search results.
- Use the existing `user_memory` or add a lightweight SQLite store for tracking sessions.

### 10.2 Add authentication and secure user sessions
- For Streamlit, enable login using session cookies or token-based access.
- For WhatsApp, verify Twilio request signatures and use HTTPS for the webhook.
- Store API keys and secret tokens securely in environment variables, not source code.
- Add role-based access if the dashboard or admin views are developed.

### 10.3 Support additional document sources
- Extend `ingest.py` to load PDFs, Word documents, or files from `data/`.
- Use LangChain document loaders like `PyPDFLoader`, `UnstructuredFileLoader`, or custom file readers.
- Add a file ingestion step that normalizes text from multiple file formats before embedding.
- Keep the Chroma store updated whenever new documents are added.

### 10.4 Add richer conversation intents and routing
- Add an intent classification step before retrieval, using either a small LLM prompt or a lightweight classifier.
- Categorize queries as product info, service inquiry, support, or print request.
- Route each category to specialized prompts or handler logic.
- Use intent labels to improve fallback accuracy and to log query types.

### 10.5 Improve fallback handling for multilingual and regional queries
- Use language detection libraries such as `langdetect` or `fasttext`.
- Add separate fallback messages for English and Roman Hinglish.
- Update prompt logic to preserve translation style and local phrasing.
- Log fallback-triggered queries to refine keywords and response quality.

### 10.6 Add logging, monitoring, and analytics
- Add structured logs for incoming queries, retrieval results, and generated responses.
- Store logs in files or a lightweight database for later analysis.
- Track errors, performance, and user behavior.
- Use this data to improve the knowledge base and prompt design.

## 11. Project Advantages
- Uses real website content rather than pure generative memory.
- Protects the business by refusing print-shop claims.
- Supports both a web chat and WhatsApp channel.
- Local vector DB avoids external storage costs.
- Clear modular separation between scraping, UI, and messaging.

## 12. Conclusion
This report describes the full GCG_Print_Bot project, the exact technologies used, why each tool was selected, and how the system processes a user query from input to response. It covers the ingestion pipeline, runtime flow, backend operations, and the reasoning behind the chosen architecture.
