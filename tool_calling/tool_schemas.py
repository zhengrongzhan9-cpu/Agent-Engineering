
import json


calculator_schema = {
    "type": "function",
    "function": {
        "name": "calculator",
        "description": "Performs basic arithmetic calculations.",
        "parameters": {
            "type": "object",
            "properties": {
                "a": {
                    "type": "number",
                    "description": "The first number"
                },
                "b": {
                    "type": "number",
                    "description": "The second number"
                },
                "operation": {
                    "type": "string",
                    "description": "The arithmetic operation",
                    "enum": [
                        "add",
                        "subtract",
                        "multiply",
                        "divide"
                    ]
                }
            },
            "required": ["a", "b", "operation"],
            "additionalProperties": False
        }
    }
}


company_lookup_schema = {
    "type": "function",
    "function": {
        "name": "company_lookup",
        "description": "Looks up basic company information from a local dataset.",
        "parameters": {
            "type": "object",
            "properties": {
                "company_name": {
                    "type": "string",
                    "description": "The company name"
                }
            },
            "required": ["company_name"],
            "additionalProperties": False
        }
    }
}


TOOLS = [
    calculator_schema,
    company_lookup_schema
]


if __name__ == "__main__":
    print(json.dumps(TOOLS, indent=4))
