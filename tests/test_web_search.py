from backend.agents.tools.web_search import search_and_summarize


def main():

    query = "Latest developments in Agentic AI in 2026"

    result = search_and_summarize(query)

    print("\nResearch Output:")
    print(result["research_output"])

    print("\nSources:")
    for source in result["sources"]:
        print(source)


if __name__ == "__main__":
    main()