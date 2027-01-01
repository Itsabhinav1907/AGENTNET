
from backend.agents.data_analysis_agent import DataAnalysisAgent


def create_agent():
    return DataAnalysisAgent(
        agent_id="edge-case-test",
        name="DataAnalysisAgent",
        capabilities=["data_analysis"],
        permissions=["analyze_data"]
    )


def execute_analysis(findings):
    agent = create_agent()

    return agent.execute(
        task="Test research data validation",
        required_capability="data_analysis",
        required_permission="analyze_data",
        context={"findings": findings}
    )


def main():

    # Test 1: Invalid numerical value
    findings = [
        {
            "metric": "EV Growth",
            "value": "invalid",
            "unit": "percent",
            "year": 2026,
            "source_url": "https://example.com/1"
        },
        {
            "metric": "EV Growth",
            "value": 25,
            "unit": "percent",
            "year": 2026,
            "source_url": "https://example.com/2"
        }
    ]

    result = execute_analysis(findings)["result"]

    assert result["total_records"] == 2
    assert result["valid_numeric_records"] == 1
    assert result["invalid_records"] == 1

    print("Test 1 passed: Invalid numerical value detected")

    # Test 2: Missing metric name
    findings = [
        {
            "metric": "",
            "value": 25,
            "unit": "percent",
            "year": 2026,
            "source_url": "https://example.com/3"
        }
    ]

    try:
        execute_analysis(findings)
        assert False, "Expected ValueError was not raised"

    except ValueError as error:
        assert "No valid numerical research findings available" in str(error)

    print("Test 2 passed: Missing metric rejected correctly")

    # Test 3: Different years must remain separate
    findings = [
        {
            "metric": "EV Growth",
            "value": 20,
            "unit": "percent",
            "year": 2025,
            "source_url": "https://example.com/4"
        },
        {
            "metric": "EV Growth",
            "value": 30,
            "unit": "percent",
            "year": 2026,
            "source_url": "https://example.com/5"
        }
    ]

    result = execute_analysis(findings)["result"]

    assert len(result["metric_analysis"]) == 2

    print("Test 3 passed: Different years analysed separately")

    print("\nAll edge-case tests passed!")


if __name__ == "__main__":
    main()
