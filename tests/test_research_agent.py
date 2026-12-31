
from backend.agents.research_agent import ResearchAgent


def main():

    # Step 1: Create ResearchAgent
    agent = ResearchAgent(
        agent_id="test-research-agent",
        name="ResearchAgent",
        capabilities=["web_research", "summarization"],
        permissions=["research", "read_data"]
    )

    # Step 2: Execute research task
    result = agent.execute(
        task="Research the latest developments in the Indian EV market.",
        required_capability="web_research",
        required_permission="research"
    )

    # Step 3: Display results
    print("\n========== RESEARCH AGENT TEST ==========")

    print("\nResearch Report:")
    print(result["result"]["research_output"])

    print("\nStructured Findings:")
    print(result["result"]["findings"])

    print("\nSources:")
    for source in result["result"]["sources"]:
        print(source)

    print("\n=========================================")


if __name__ == "__main__":
    main()
