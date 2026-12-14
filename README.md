# Simple Ollama Chatbot

A beginner-friendly chatbot built with **Python, FastAPI, HTML, CSS, and JavaScript**. It uses a model running locally through Ollama. No paid API key is needed.

## 1. Requirements

- Python 3.10 or newer
- Ollama installed and running
- A model downloaded in Ollama (the default in this project is `llama3.2`)

## 2. Download and start a model

Open a terminal and run:

```bash
ollama pull llama3.2
```

Make sure the Ollama service is running. On many Linux installations, opening the Ollama app/service is enough. You can also start it in a terminal with:

```bash
ollama serve
```

Keep that terminal open while using the chatbot. If Ollama is already running as a background service, do not start a second copy.

## 3. Set up the Python project

Open a terminal inside the extracted `ollama_simple_chatbot` folder.

### Option A: using `uv`

```bash
uv venv
source .venv/bin/activate
uv pip install -r requirements.txt
cp .env.example .env
```

### Option B: using standard Python

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

On Windows PowerShell, activate the environment with `.venv\Scripts\Activate.ps1` and copy the configuration with `Copy-Item .env.example .env`.

## 4. Run the chatbot

```bash
uvicorn main:app --reload
```

Open this address in your browser:

```text
http://127.0.0.1:8000
```

You can also check that the Python app is running at `http://127.0.0.1:8000/health`.

## 5. Change the Ollama model

Edit the `.env` file. Set `OLLAMA_MODEL` to a model that is already downloaded on your computer. For example:

```env
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2
OLLAMA_TIMEOUT=120
```

To see the models downloaded locally, run:

```bash
ollama list
```

If you change `.env`, restart the FastAPI server.

## How it works

1. The user types a message in the HTML page.
2. JavaScript sends the conversation history to the Python `POST /chat` endpoint.
3. FastAPI sends the messages to Ollama's local `POST /api/chat` endpoint.
4. Ollama generates a reply using the selected local model.
5. FastAPI returns the reply, and JavaScript displays it in the chat window.

The browser keeps conversation history in memory and sends it with each request. Refreshing the page or clicking **New chat** clears that history. This is a simple demo and does not include user accounts or a database.

## Project structure

```text
ollama_simple_chatbot/
├── main.py                 # FastAPI backend and Ollama connection
├── requirements.txt        # Python dependencies
├── .env.example            # Example configuration
├── .gitignore
├── README.md
└── static/
    ├── index.html          # Chat page
    ├── style.css           # Page styling
    └── app.js              # Sends messages and updates the chat
```

## Troubleshooting

- **Cannot connect to Ollama:** Start Ollama and confirm that its local service is available at `http://localhost:11434`.
- **Model not found:** Run `ollama pull llama3.2`, or update `OLLAMA_MODEL` to the name shown by `ollama list`.
- **Slow first reply:** The first request may take longer because Ollama needs to load the model into memory. Smaller models generally run more comfortably on lower-spec computers.
