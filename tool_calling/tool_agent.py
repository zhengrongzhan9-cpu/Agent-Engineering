
import json
import os
from pathlib import Path

from jsonschema import validate, ValidationError
from tools import calculator, company_lookup
from tool_schemas import TOOLS


# 1. Tool Registry
TOOL_REGISTRY = {
    "calculator": calculator,
    "company_lookup": company_lookup
}


# 2. Schema Registry
SCHEMA_REGISTRY = {}

for tool in TOOLS:
    name = tool["function"]["name"]
    parameters = tool["function"]["parameters"]

    SCHEMA_REGISTRY[name] = parameters


# 3. Execute Tool
def execute_tool(function_name, arguments_json):

    if function_name not in TOOL_REGISTRY:
        return "Error: Unknown tool"

    try:
        arguments = json.loads(arguments_json)

        validate(
            instance=arguments,
            schema=SCHEMA_REGISTRY[function_name]
        )

        function = TOOL_REGISTRY[function_name]

        result = function(**arguments)

        return result

    except json.JSONDecodeError:
        return "Error: Invalid JSON"

    except ValidationError as e:
        return f"Error: Invalid arguments: {e.message}"

    except Exception as e:
        return f"Error: Tool execution failed: {e}"


# 4. Request LLM
def request_llm(messages):

    import requests
    from dotenv import load_dotenv

    env_path = Path(__file__).resolve().parent.parent / ".env"
    load_dotenv(env_path)

    api_key = os.getenv("LLM_API_KEY")
    base_url = os.getenv("LLM_BASE_URL")
    model = os.getenv("LLM_MODEL")

    if not all([api_key, base_url, model]):
        raise ValueError("Missing LLM configuration in .env")

    response = requests.post(
        base_url.rstrip("/") + "/chat/completions",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        },
        json={
            "model": model,
            "messages": messages,
            "tools": TOOLS,
            "tool_choice": "auto"
        },
        timeout=60
    )

    response.raise_for_status()

    return response.json()["choices"][0]["message"]


# 5. Agent Loop
def run_agent(question, request_model=request_llm, max_turns=5):

    messages = [
        {
            "role": "system",
            "content": (
                "Use tools when necessary. "
                "Do not fabricate tool results."
            )
        },
        {
            "role": "user",
            "content": question
        }
    ]

    tool_history = []

    for turn in range(max_turns):

        message = request_model(messages)

        messages.append(message)

        tool_calls = message.get("tool_calls") or []

        if not tool_calls:
            return message.get("content"), tool_history

        for tool_call in tool_calls:

            function_name = tool_call["function"]["name"]

            arguments_json = tool_call["function"]["arguments"]

            result = execute_tool(
                function_name,
                arguments_json
            )

            tool_history.append({
                "tool": function_name,
                "arguments": arguments_json,
                "result": result
            })

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call["id"],
                "content": json.dumps(
                    result,
                    ensure_ascii=False
                )
            })

    return "Error: Maximum turns reached", tool_history


# 6. Main Program
if __name__ == "__main__":

    question = input("Enter your question: ")

    answer, history = run_agent(question)

    print("\nTool Calls:")
    print(json.dumps(history, indent=4, ensure_ascii=False))

    print("\nFinal Answer:")
    print(answer)
