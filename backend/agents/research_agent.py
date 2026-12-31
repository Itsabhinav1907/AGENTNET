
import json

from backend.agents.base_agent import BaseAgent
from backend.agents.llm_client import generate_response
from backend.agents.tools.tavily_search import search_web
from backend.agents.research_schemas import ResearchOutput

class ResearchAgent(BaseAgent):

    def run(self, task: str, context: dict):

        # Step 1: Search the web
        search_results = search_web(task)

        # Step 2: Prepare retrieved information
        sources = search_results["results"]

        context_text = ""

        for index, item in enumerate(sources, start=1):
            context_text += f"""
Source {index}
Title: {item['title']}
URL: {item['url']}
Content: {item['content']}
"""

        # Step 3: Generate structured research output
        prompt = f"""
You are ResearchAgent in AGENTNET.

Research Task:
{task}

Retrieved Web Information:
{context_text}

Return ONLY valid JSON with this structure:

{{
    "research_report": "A detailed research report",
    "findings": [
        {{
            "metric": "metric name",
            "value": 0,
            "unit": "unit",
            "year": 2026,
            "source_url": "source URL"
        }}
    ]
}}

Instructions:
1. Use only the supplied web information.
2. Extract numerical findings only when supported by sources.
3. Do not invent numerical values.
4. Include the relevant source URL for every finding.
5. Use null for unavailable values.
6. If no reliable numerical findings are available,
   return an empty findings list.
7. Make the research report informative and structured.
8. Return valid JSON without Markdown code fences.
"""

        # Step 4: Ask Gemini to generate the output
        response = generate_response(prompt)

        # Step 5: Parse JSON
        try:
            parsed_data = json.loads(response)

            research_data = ResearchOutput.model_validate(
                parsed_data
            )

        except Exception as error:
            raise ValueError(
                f"ResearchAgent output validation failed: {error}"
            ) from error

        # Step 6: Return report and structured findings
        return {
            "agent": self.name,
            "research_task": task,
            "research_output": research_data.research_report,
            "findings": [
                finding.model_dump(mode="json")
                for finding in research_data.findings
            ],
            "sources": [
                {
                    "title": item["title"],
                    "url": item["url"]
                }
                for item in sources
            ]
        }
