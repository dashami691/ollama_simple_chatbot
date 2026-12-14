
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import List, Literal
from pathlib import Path
from dotenv import load_dotenv
import os
import httpx

# Project folder
BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"

# Load API key from .env
load_dotenv(BASE_DIR / ".env")

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# Gemini configuration
MODEL_NAME = "gemini-3.5-flash-lite"

GEMINI_URL = (
    f"https://generativelanguage.googleapis.com/v1beta/"
    f"models/{MODEL_NAME}:generateContent"
)

# Create FastAPI application
app = FastAPI(title="Gemini AI Chatbot")

# Serve CSS and JavaScript
app.mount(
    "/static",
    StaticFiles(directory=str(STATIC_DIR)),
    name="static"
)


# Message schema
class ChatMessage(BaseModel):
    role: Literal["user", "assistant", "system"]
    content: str


# Chat request schema
class ChatRequest(BaseModel):
    messages: List[ChatMessage]


# Home page
@app.get("/")
def home():
    return FileResponse(STATIC_DIR / "index.html")


# Chat API
@app.post("/chat")
async def chat(request: ChatRequest):

    if not GEMINI_API_KEY:
        raise HTTPException(
            status_code=500,
            detail="Gemini API key is missing."
        )

    # Prepare conversation history
    contents = []
    system_messages = []

    for message in request.messages:

        if message.role == "system":
            system_messages.append(message.content)
            continue

        # Gemini uses "model" instead of "assistant"
        role = (
            "model"
            if message.role == "assistant"
            else "user"
        )

        # Add message to conversation
        if contents and contents[-1]["role"] == role:
            contents[-1]["parts"].append(
                {"text": message.content}
            )
        else:
            contents.append({
                "role": role,
                "parts": [{"text": message.content}]
            })

    if not contents or contents[0]["role"] != "user":
        raise HTTPException(
            status_code=400,
            detail="Please send a user message first."
        )

    # Prepare Gemini request
    payload = {
        "contents": contents
    }

    if system_messages:
        payload["systemInstruction"] = {
            "parts": [
                {"text": "\n".join(system_messages)}
            ]
        }

    try:
        # Send request to Gemini
        async with httpx.AsyncClient(timeout=60.0) as client:

            response = await client.post(
                GEMINI_URL,
                headers={
                    "x-goog-api-key": GEMINI_API_KEY,
                    "Content-Type": "application/json"
                },
                json=payload
            )

            response.raise_for_status()

            result = response.json()

            # Extract AI response
            parts = result["candidates"][0]["content"]["parts"]

            bot_reply = "".join(
                part["text"]
                for part in parts
                if "text" in part
            )

            if not bot_reply:
                raise HTTPException(
                    status_code=502,
                    detail="Gemini returned an empty response."
                )

            return {
                "response": bot_reply
            }

    except httpx.HTTPStatusError as error:

        if error.response.status_code == 429:
            raise HTTPException(
                status_code=429,
                detail="Gemini API limit reached. Please try again later."
            )

        try:
            error_data = error.response.json()
            error_message = error_data.get(
                "error", {}
            ).get("message", "Unknown Gemini API error.")
        except ValueError:
            error_message = error.response.text[:500]

        raise HTTPException(
            status_code=502,
            detail=f"Gemini API error: {error_message}"
        )

    except httpx.ConnectError:
        raise HTTPException(
            status_code=503,
            detail="Unable to connect. Check your internet connection."
        )

    except (KeyError, IndexError, TypeError):
        raise HTTPException(
            status_code=502,
            detail="Invalid response received from Gemini."
        )

    except httpx.RequestError:
        raise HTTPException(
            status_code=503,
            detail="Could not connect to Gemini API."
        )
