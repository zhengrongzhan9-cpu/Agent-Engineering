
import json
from pathlib import Path

from tool_agent import execute_tool, run_agent


test_cases = [
    {
        "name": "Calculator multiplication",
        "tool": "calculator",
        "arguments": {
            "a": 123,
            "b": 456,
            "operation": "multiply"
        },
        "expected": 56088
    },
    {
        "name": "Division by zero",
        "tool": "calculator",
        "arguments": {
            "a": 100,
            "b": 0,
            "operation": "divide"
        },
        "expected": "Error: Cannot divide by zero"
    },
    {
        "name": "Company lookup",
        "tool": "company_lookup",
        "arguments": {
            "company_name": "NVIDIA"
        },
        "expected": {
            "name": "NVIDIA",
            "industry": "Semiconductors",
            "ticker": "NVDA"
        }
    },
    {
        "name": "Company not found",
        "tool": "company_lookup",
        "arguments": {
            "company_name": "Unknown"
        },
        "expected": "Error: Company not found"
    },
    {
        "name": "Invalid argument type",
        "tool": "calculator",
        "arguments": {
            "a": "hello",
            "b": 456,
            "operation": "multiply"
        },
        "expected": "Error: Invalid arguments"
    },
    {
        "name": "Missing argument",
        "tool": "calculator",
        "arguments": {
            "a": 123,
            "operation": "multiply"
        },
        "expected": "Error: Invalid arguments"
    },
    {
        "name": "Invalid operation",
        "tool": "calculator",
        "arguments": {
            "a": 123,
            "b": 456,
            "operation": "power"
        },
        "expected": "Error: Invalid arguments"
    },
    {
        "name": "Unknown tool",
        "tool": "unknown_tool",
        "arguments": {},
        "expected": "Error: Unknown tool"
    },
    {
        "name": "Invalid JSON",
        "tool": "calculator",
        "arguments": '{"a": 123,}',
        "expected": "Error: Invalid JSON"
    }
]


def run_tests():

    results = []

    for case in test_cases:

        arguments = case["arguments"]

        if isinstance(arguments, dict):
            arguments = json.dumps(arguments)

        actual = execute_tool(
            case["tool"],
            arguments
        )

        expected = case["expected"]

        if expected == "Error: Invalid arguments":
            passed = (
                isinstance(actual, str)
                and actual.startswith(expected)
            )
        else:
            passed = actual == expected

        results.append({
            "test": case["name"],
            "tool": case["tool"],
            "arguments": case["arguments"],
            "expected": expected,
            "actual": actual,
            "passed": passed
        })


    # Simulate a model tool call and verify the Agent Loop
    def fake_llm(messages):

        if messages[-1]["role"] == "user":
            return {
                "role": "assistant",
                "content": None,
                "tool_calls": [
                    {
                        "id": "call_1",
                        "type": "function",
                        "function": {
                            "name": "calculator",
                            "arguments": json.dumps({
                                "a": 123,
                                "b": 456,
                                "operation": "multiply"
                            })
                        }
                    }
                ]
            }

        assert messages[-1]["role"] == "tool"
        assert messages[-1]["tool_call_id"] == "call_1"
        assert json.loads(messages[-1]["content"]) == 56088

        return {
            "role": "assistant",
            "content": "The answer is 56088."
        }


    try:
        answer, history = run_agent(
            "123 times 456",
            request_model=fake_llm
        )

        passed = (
            answer == "The answer is 56088."
            and len(history) == 1
            and history[0]["result"] == 56088
        )

        actual = {
            "answer": answer,
            "tool_history": history
        }

    except Exception as e:
        passed = False
        actual = str(e)

    results.append({
        "test": "Simulated Agent Loop",
        "expected": "Successful tool call and feedback",
        "actual": actual,
        "passed": passed
    })


    # Calculate test results
    total = len(results)
    passed_count = sum(item["passed"] for item in results)

    report = {
        "test_mode": "offline",
        "total_tests": total,
        "passed_tests": passed_count,
        "failed_tests": total - passed_count,
        "pass_rate": passed_count / total,
        "results": results
    }


    # Save test results
    output_path = (
        Path(__file__).resolve().parent
        / "tool_test_results.json"
    )

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(
            report,
            f,
            indent=4,
            ensure_ascii=False
        )


    # Print test results
    for item in results:

        status = "PASS" if item["passed"] else "FAIL"

        print(f"{item['test']}: {status}")

    print(f"\nPassed: {passed_count}/{total}")
    print(f"Pass Rate: {passed_count / total:.2%}")
    print(f"Results saved to: {output_path}")


if __name__ == "__main__":
    run_tests()
