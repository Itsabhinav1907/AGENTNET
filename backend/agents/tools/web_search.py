import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)


def search_and_summarize(query: str) -> dict:

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=f"""
        Research the following topic using Google Search.

        Topic: {query}

        Requirements:
        1. Find relevant and recent information.
        2. Summarize the important findings.
        3. Include source URLs where available.
        4. Distinguish verified information from uncertainty.
        """,
        config=types.GenerateContentConfig(
            tools=[
                types.Tool(
                    google_search=types.GoogleSearch()
                )
            ]
        )
    )

    return {
        "research_output": response.text,
        "sources": [
            chunk.web.uri
            for chunk in (
                response.candidates[0].grounding_metadata.grounding_chunks or []
            )
            if chunk.web and chunk.web.uri
        ] if response.candidates and response.candidates[0].grounding_metadata else []
    }