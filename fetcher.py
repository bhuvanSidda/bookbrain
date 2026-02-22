import json
import os

import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"))

_client = None


def _get_client():
    global _client
    if _client is None:
        _client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    return _client


def fetch_page(url):
    resp = requests.get(url, headers={"User-Agent": "BookBrain/1.0"}, timeout=15)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")
    for tag in soup(["script", "style", "nav", "footer", "header", "aside"]):
        tag.decompose()
    text = soup.get_text(separator="\n", strip=True)
    return text[:8000]


def summarize(text):
    prompt = (
        "You are a bookmark assistant. Given a web page's text content, return JSON with:\n"
        '- "title": a short descriptive title\n'
        '- "summary": 2-3 sentence summary of the content\n'
        '- "tags": comma-separated tags (3-6 tags, lowercase)\n\n'
        "Page content:\n" + text
    )
    client = _get_client()
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            max_output_tokens=1024,
        ),
    )
    return json.loads(response.text)


def save(url, note=None):
    text = fetch_page(url)
    result = summarize(text)
    return result["title"], result["summary"], result["tags"]
