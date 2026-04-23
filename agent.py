from google import genai
from google.genai import types

client = genai.Client(api_key="AIzaSyCoKRwdVqZhgIoGHKsJmAr2Jz9oZKnqtxI")

def calculate(expression: str) -> str:
    """Vypočítá matematický výraz."""
    try:
        result = eval(expression)
        return str(result)
    except Exception as e:
        return f"Chyba: {e}"

calculator_tool = types.Tool(
    function_declarations=[
        types.FunctionDeclaration(
            name="calculate",
            description="Vypočítá matematický výraz, např. '2 + 2' nebo '15 * 4'",
            parameters=types.Schema(
                type=types.Type.OBJECT,
                properties={
                    "expression": types.Schema(
                        type=types.Type.STRING,
                        description="Matematický výraz k výpočtu"
                    )
                },
                required=["expression"]
            )
        )
    ]
)

def run_agent(user_message: str):
    print(f"\nUživatel: {user_message}")
    
    messages = [{"role": "user", "parts": [{"text": user_message}]}]
    
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=messages,
        config=types.GenerateContentConfig(tools=[calculator_tool])
    )
    
    while response.candidates[0].content.parts[0].function_call:
        function_call = response.candidates[0].content.parts[0].function_call
        tool_name = function_call.name
        tool_args = dict(function_call.args)
        
        print(f"Model volá tool: {tool_name}({tool_args})")
        
        tool_result = calculate(tool_args["expression"])
        print(f"Výsledek toolu: {tool_result}")
        
        messages.append({"role": "model", "parts": [{"function_call": function_call}]})
        messages.append({
            "role": "user",
            "parts": [{"function_response": {
                "name": tool_name,
                "response": {"result": tool_result}
            }}]
        })
        
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=messages,
            config=types.GenerateContentConfig(tools=[calculator_tool])
        )
    
    print(f"Agent: {response.text}")

if __name__ == "__main__":
    run_agent("Kolik je 347 krát 89? A pak mi řekni jestli je výsledek větší než 30000.")
