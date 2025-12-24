from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import requests

app = FastAPI()

API_KEY = "AIzaSyDlEVhNsztaYWRZnVeC0G3eZ-dg9lp4PGI"
API_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent"

class SummarizeRequest(BaseModel):
    text: str

class SummarizeResponse(BaseModel):
    summary: str
    model: str

@app.post("/summarize", response_model=SummarizeResponse)
def summarize_text(request: SummarizeRequest):
    payload = {
        "contents": [
            {
                "parts": [
                    {
                        "text": f"Summarize the following text:\n{request.text}"
                    }
                ]
            }
        ]
    }

    headers = {
        "Content-Type": "application/json"
    }

    params = {
        "key": API_KEY
    }

    response = requests.post(
        API_URL,
        headers=headers,
        params=params,
        json=payload,
        timeout=30
    )

    if response.status_code == 401:
        raise HTTPException(status_code=401, detail="Unauthorized - invalid API key")
    elif response.status_code == 429:
        raise HTTPException(status_code=429, detail="Rate limit exceeded")
    elif response.status_code != 200:
        raise HTTPException(status_code=response.status_code, detail=response.text)

    data = response.json()

    return {
        "summary": data["candidates"][0]["content"]["parts"][0]["text"],
        "model": data.get("modelVersion", "gemini-2.5-flash")
    }
