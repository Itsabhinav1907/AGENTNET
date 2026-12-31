import os
from dotenv import load_dotenv
from tavily import TavilyClient

load_dotenv()

API_KEY = os.getenv("TAVILY_API_KEY")

if not API_KEY:
    raise ValueError("TAVILY_API_KEY not found in .env")

client = TavilyClient(api_key=API_KEY)


def search_web(query: str) -> dict:

    response = client.search(
        query=query,
        search_depth="basic",
        max_results=5,
        include_answer=True
    )

    results = []

    for item in response.get("results", []):
        results.append({
            "title": item.get("title"),
            "url": item.get("url"),
            "content": item.get("content")
        })

    return {
        "answer": response.get("answer"),
        "results": results
    }