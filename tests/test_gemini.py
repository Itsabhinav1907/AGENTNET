from backend.agents.llm_client import generate_response


def main():

    prompt = """
    Explain what an AI agent is in simple terms.
    Give three important characteristics.
    """

    response = generate_response(prompt)

    print("\nGemini Response:")
    print(response)


if __name__ == "__main__":
    main()