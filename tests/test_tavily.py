from backend.agents.tools.tavily_search import search_web


def main():

    query = "Latest developments in Agentic AI in 2026"

    result = search_web(query)

    print("\nTavily Search Answer:")
    print(result["answer"])

    print("\nSearch Results:")

    for item in result["results"]:
        print("\nTitle:", item["title"])
        print("URL:", item["url"])
        print("Content:", item["content"])


if __name__ == "__main__":
    main()