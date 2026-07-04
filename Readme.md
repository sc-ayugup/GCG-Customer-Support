# GCG Print Bot

GCG Print Bot is an AI-powered business support assistant for GCG Enterprise Solutions. It helps users ask questions about enterprise printing equipment, IT services, AV systems, digital transformation, and related business solutions using content sourced from the official GCG website.

The project combines a retrieval-augmented generation (RAG) pipeline with a conversational interface so that responses are grounded in real website content rather than being generated from memory alone.

---

## 1. Project Overview

This project has three main parts:

1. Data ingestion and knowledge base creation
   - The system scrapes selected GCG web pages.
   - The content is cleaned and split into chunks.
   - Each chunk is embedded and stored in a local vector database.

2. AI-powered chatbot experience
   - A Streamlit web app provides a chat interface for users.
   - The bot retrieves the most relevant information from the knowledge base.
   - It uses an LLM to generate a response that is professional, context-aware, and business-focused.

3. WhatsApp bot integration
   - A Flask-based endpoint allows the same AI assistant to be exposed through WhatsApp using Twilio.
   - Each user can have independent conversation memory.

---

## 2. What This Project Solves

The bot is designed for customers and prospects who want to:

- ask questions about GCG services and product categories
- understand digital transformation offerings
- get help with IT services, AV systems, and print-related hardware solutions
- receive quick answers in a conversational way
- interact through either a web chat or WhatsApp

It is especially useful for B2B conversations where users want fast, reliable, and professional support.

---

## 3. Core Features

- AI-powered answer generation using a large language model
- Retrieval-based search over website content
- Local vector database storage with Chroma
- Conversation memory for follow-up questions
- Support for English and Roman Hinglish responses
- A business-safe response layer for print-shop-style requests
- A graceful fallback message when exact information is not found
- Web-based chat UI and WhatsApp bot support

---

## 4. Tech Stack

### Programming Language
- Python

### Web and Chat Interfaces
- Streamlit for the web chatbot UI
- Flask for the WhatsApp webhook backend
- Twilio for WhatsApp messaging integration

### AI and NLP Stack
- LangChain for orchestration of the RAG pipeline
- LangChain Community for vector store and embedding integrations
- Hugging Face sentence transformers for embeddings
- Groq LLM API for response generation

### Knowledge Base and Search
- Chroma DB as the local vector database
- BeautifulSoup for HTML parsing
- Requests for fetching website pages
- Recursive chunking for document splitting

### Environment and Configuration
- python-dotenv for loading environment variables

---

## 5. Project Structure

- app.py
  - Streamlit-based chatbot interface
- whatsapp_bot.py
  - Flask + Twilio WhatsApp bot implementation
- ingest.py
  - Scrapes GCG website content and builds the vector database
- requirements.txt
  - Python dependencies
- chroma_db/
  - Local Chroma vector database files
- data/
  - Project data folder

---

## 6. How the System Works

### A. Knowledge Ingestion Workflow

The ingestion pipeline is responsible for building the bot’s knowledge base.

1. The script reads a predefined list of GCG URLs from ingest.py.
2. Each page is fetched using requests.
3. The HTML is parsed with BeautifulSoup.
4. Noise such as headers, footers, scripts, and styles is removed.
5. The remaining text is cleaned and converted into document chunks.
6. Each chunk is embedded with Hugging Face embeddings.
7. The embeddings are stored in Chroma for later retrieval.

### B. Query Handling Workflow

When a user asks a question, the workflow is:

1. The user enters a message through the Streamlit app or WhatsApp.
2. The app checks whether the question looks like a print-shop-style request.
3. If it is a print-shop-style request, the bot uses a safe fallback message instead of pretending to offer printing services.
4. Otherwise, the user query is converted into a retrieval search.
5. The most relevant chunks are retrieved from Chroma.
6. The retrieved context is passed to the LLM with a business-specific prompt.
7. The LLM generates a grounded answer.
8. The answer is shown to the user in the interface or WhatsApp reply.

---

## 7. Workflow Diagram

```mermaid
flowchart TD
    A[Start] --> B[Load GCG website URLs]
    B --> C[Fetch HTML pages]
    C --> D[Clean and extract main content]
    D --> E[Split content into chunks]
    E --> F[Generate embeddings]
    F --> G[Store embeddings in Chroma DB]
    G --> H[User sends query]
    H --> I{Is it a print-shop-style request?}
    I -->|Yes| J[Return fallback / redirect message]
    I -->|No| K[Retrieve relevant chunks from Chroma]
    K --> L[Send context + query to Groq LLM]
    L --> M[Generate grounded response]
    M --> N[Show answer in UI or WhatsApp]
    J --> N
```

---

## 8. End-to-End Runtime Flow

```mermaid
flowchart LR
    A[User Query] --> B[Streamlit App or WhatsApp Webhook]
    B --> C[Input validation and business logic]
    C --> D[Retrieval from Chroma DB]
    D --> E[Prompt + context to Groq LLM]
    E --> F[Final answer]
    F --> G[Display response to user]
```

---

## 9. Important Design Values and Project Aspects

### 9.1 Business Accuracy
The system is designed to answer based on retrieved website content, which helps reduce hallucinations and keeps the responses aligned to the company’s actual services and messaging.

### 9.2 B2B-Focused Identity
The bot is explicitly configured to act as a business support assistant for GCG and not as a print shop. This is important for avoiding confusion around services such as printing, proofs, and order-based production requests.

### 9.3 Context-Grounded Responses
The LLM does not answer from general knowledge alone. It uses retrieved documents from the knowledge base before generating its answer.

### 9.4 Conversational Memory
Follow-up questions are handled better because the system keeps recent chat history for the same user. This improves continuity in multi-turn conversations.

### 9.5 Multilingual Support
The system supports English and Roman Hinglish, making it more accessible for diverse users.

### 9.6 Human Escalation Path
If the bot cannot find the needed information, it provides a contact fallback so users can reach the business directly.

### 9.7 Local Knowledge Base
The vector database is stored locally in the project, which makes development and testing simpler and avoids relying on an external database during early use.

### 9.8 Modular Architecture
The project is separated into ingestion, interface, and messaging layers, which makes it easier to extend or deploy in different environments.

---

## 10. Installation

### Prerequisites
- Python 3.9 or newer
- Internet access for scraping and LLM requests
- A Groq API key

### Step 1: Clone the repository

```bash
git clone <your-repo-url>
cd GCG_Print_Bot
```

### Step 2: Create a virtual environment

```bash
python -m venv .venv
.venv\Scripts\activate
```

### Step 3: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Create a .env file

```env
GROQ_API_KEY=your_groq_api_key_here
```

---

## 11. How to Run the Project

### Run the web chatbot

```bash
streamlit run app.py
```

### Run the WhatsApp bot server

```bash
python whatsapp_bot.py
```

### Build or refresh the knowledge base

```bash
python ingest.py
```

> The ingestion step should be run whenever you want to update the knowledge base from the website content.

---

## 12. Notes on Current Behavior

- The current knowledge base is built from the URLs defined in ingest.py.
- The bot is tuned to respond as a B2B support assistant rather than a print-shop ordering service.
- If a user asks for print-shop-style actions such as printing files, proofs, or ordering physical printed materials, the bot responds with a safe fallback message.
- The retrieval results are based on semantic similarity using embeddings stored in Chroma.

---

## 13. Future Improvements

Possible improvements for the project include:

- adding a better admin dashboard for content updates
- adding support for more languages
- improving evaluation and testing of responses
- adding logging and analytics for chatbot usage
- deploying the app to cloud infrastructure
- adding a more advanced retrieval pipeline with reranking

---

## 14. Summary

GCG Print Bot is a practical AI assistant that connects company website knowledge with conversational interfaces. It is built around retrieval-augmented generation, local vector search, multilingual behavior, and business-safe response handling. The project shows how a company can expose valuable information through a modern chatbot experience on both the web and WhatsApp.
