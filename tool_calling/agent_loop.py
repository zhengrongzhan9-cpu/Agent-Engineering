
import os
import json
from pathlib import Path

from openai import OpenAI
from dotenv import load_dotenv

from tool_schemas import TOOLS
from tool_agent import execute_tool


# 1. Configuration

BASE_DIR = Path(__file__).resolve().parent
PROJECT_DIR = BASE_DIR.parent

load_dotenv(PROJECT_DIR / ".env")

MODEL = os.getenv("LLM_MODEL")

client = OpenAI(
    api_key=os.getenv("LLM_API_KEY"),
    base_url=os.getenv("LLM_BASE_URL")
)

MAX_STEPS = 10

TRACE_PATH = BASE_DIR / "agent_loop_trace.json"


# 2. Save execution trace

def save_trace(trace):

    with open(TRACE_PATH, "w", encoding="utf-8") as f:
        json.dump(
            trace,
            f,
            indent=4,
            ensure_ascii=False,
            default=str
        )


# 3. Agent Loop

def run_agent(user_input):

    messages = [
        {
            "role": "system",
            "content": (
                "You are a helpful financial analysis agent. "
                "Use available tools when necessary. "
                "Use the calculator for numerical calculations. "
                "Do not invent financial data. "
                "If data is unavailable, explain the limitation. "
                "Answer in the user's language."
            )
        },
        {
            "role": "user",
            "content": user_input
        }
    ]

    trace = {
        "user_input": user_input,
        "steps": [],
        "status": "running",
        "final_answer": None
    }

    try:

        for step in range(1, MAX_STEPS + 1):

            print(f"\n===== Step {step} =====")

            # 4. Call the LLM

            response = client.chat.completions.create(
                model=MODEL,
                messages=messages,
                tools=TOOLS,
                tool_choice="auto",
                extra_body={"thinking": {"type": "disabled"}}
            )

            message = response.choices[0].message

            # 5. Save the assistant message

            messages.append(
                message.model_dump(exclude_none=True)
            )

            step_record = {
                "step": step,
                "assistant_content": message.content,
                "tool_calls": []
            }

            trace["steps"].append(step_record)

            # 6. Check termination condition

            if not message.tool_calls:

                final_answer = message.content or ""

                if not final_answer:
                    trace["status"] = "no_final_answer"
                    return "Error: No final answer received."

                trace["status"] = "completed"
                trace["final_answer"] = final_answer

                return final_answer

            # 7. Execute requested tools

            for tool_call in message.tool_calls:

                function_name = tool_call.function.name
                arguments_json = tool_call.function.arguments

                print(f"Tool: {function_name}")
                print(f"Arguments: {arguments_json}")

                result = execute_tool(
                    function_name,
                    arguments_json
                )

                print(f"Result: {result}")

                # 8. Record tool execution

                step_record["tool_calls"].append({
                    "tool_call_id": tool_call.id,
                    "tool_name": function_name,
                    "arguments": arguments_json,
                    "result": result
                })

                # 9. Return tool result to the LLM

                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": (
                        result if isinstance(result, str)
                        else json.dumps(
                            result,
                            ensure_ascii=False,
                            default=str
                        )
                    )
                })

        # 10. Maximum steps reached

        trace["status"] = "max_steps_reached"

        return "Error: Maximum steps reached."

    except Exception as e:

        trace["status"] = "error"
        trace["error"] = str(e)

        return f"Error: {e}"

    finally:

        save_trace(trace)


# 11. Program entry point

if __name__ == "__main__":

    user_input = input("Enter your question: ")

    final_answer = run_agent(user_input)

    print("\n===== Final Answer =====")
    print(final_answer)
