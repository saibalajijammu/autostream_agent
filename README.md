# AutoStream Agents

A lightweight AI assistant for lead capture and contextual responses. The project combines intent classification, retrieval augmented generation (RAG), and a simple stateful lead collection flow.

## Run the Project Locally

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Set up environment variables

Create a `.env` file in the project root with:

```env
GOOGLE_API_KEY=your_google_api_key_here
```

### 3. Run the CLI agent

```bash
python main.py
```

This starts a terminal-based chat loop. The agent will classify incoming user messages, answer normal questions with contextual RAG, and enter a lead capture flow when it detects high intent.

### 4. Run the Streamlit app

```bash
streamlit run app.py
```

This launches a browser-based chat UI using the same core logic but with session-state management in Streamlit.

## Architecture Explanation

AutoStream is built with a modular, agent-inspired architecture. The main components are:

- `llm.py` — connects to Google Gemini for prompt-based text generation.
- `intent.py` — classifies user input into `greeting`, `inquiry`, or `high_intent`.
- `rag.py` — builds a FAISS vector store from `data.json` and retrieves relevant context for the agent.
- `memory.py` — stores intermediate lead-capture fields: name, email, platform.
- `tools.py` — persists captured leads into `autostream_leads.db` using SQLite.

The design is aligned with LangGraph / AutoGen thinking: separate reasoning, memory, and action layers; an LLM-driven intent classifier; and a retrieval component feeding the model only the most relevant context. This helps keep the assistant deterministic for lead capture while still allowing flexible conversational responses.

State is managed explicitly using several layers:

- CLI flow uses local variables: `collecting`, `step`, and an instance of `Memory()`.
- Streamlit flow uses `st.session_state` to persist `db`, `memory`, `collecting`, `step`, `messages`, and `processing` across reruns.
- The vector database is created once per session and queried by `retrieve_context()`.
- Lead capture is gated by a strict three-step state machine, ensuring the agent only stores a lead once all fields are completed.

## WhatsApp Deployment via Webhooks

To integrate this agent with WhatsApp, use a webhook-based WhatsApp Business API provider such as Meta's API or Twilio.

### Basic webhook flow

1. Configure your WhatsApp webhook URL in the provider dashboard.
2. When a message arrives, the webhook receives a payload containing the sender ID and message text.
3. Look up or initialize a conversation session keyed by the sender ID.
4. Forward the text through the same agent logic:
   - `detect_intent()` for intent classification.
   - `retrieve_context()` for RAG answers.
   - `Memory` + `collecting`/`step` logic for lead capture.
5. Send the generated reply back through the WhatsApp API.

### State management in WhatsApp

Use a persistent session store keyed by the WhatsApp sender:

- `collecting` — whether the user is inside the lead-capture flow.
- `step` — which lead field is expected next.
- `memory` — partial lead data.

For production, store these states in Redis, a database, or another durable session store so the conversation survives restarts.

### Notes

- Keep webhook endpoints secured and verify provider signatures.
- Persist leads in SQLite or a production data store.
- Use the same core logic from `main.py`/`app.py` so WhatsApp behaves like the local assistant.

## Files Overview

- `main.py` — CLI-based runtime entrypoint.
- `app.py` — Streamlit UI entrypoint.
- `intent.py` — intent classification using the LLM.
- `rag.py` — vector search and context retrieval.
- `llm.py` — Google Gemini integration.
- `memory.py` — lead collection data model.
- `tools.py` — lead persistence helper.
- `data.json` — knowledge source for RAG.
- `autostream_leads.db` — SQLite lead store generated at runtime.
