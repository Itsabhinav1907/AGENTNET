from backend.agents.research_agent import ResearchAgent

agent = ResearchAgent(
    agent_id="AG001",
    name="ResearchAgent",
    capabilities=[
        "web_research",
        "summarization",
        "data_analysis"
    ],
    permissions=[
        "research",
        "read_data"
    ]
)

result = agent.execute(
    task="Research the latest developments in Agentic AI",
    required_capability="web_research",
    required_permission="research"
)

print(result)