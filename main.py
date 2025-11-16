import os
import sys
from dotenv import load_dotenv
from google import genai
from google.genai import types
from functions.get_file_content import schema_get_file_content, get_file_content
from functions.get_files_info import schema_get_files_info, get_files_info
from functions.run_python_code import schema_run_python_file, run_python_file
from functions.write_file import schema_write_file, write_file

available_functions = types.Tool(
    function_declarations=[
        schema_get_files_info,
        schema_get_file_content,
        schema_run_python_file,
        schema_write_file
    ]
)

name_to_function = {
    "get_file_content" : get_file_content,
    "get_files_info" : get_files_info,
    "run_python_file": run_python_file,
    "write_file" : write_file
}

def call_function(function_call_part, verbose=False):

    function_name = function_call_part.name
    args = function_call_part.args
    args['working_directory'] = "calculator"
    if verbose:
        print(f"Calling function: {function_name}({args})")       
    else:
        print(f" - Calling function: {function_name}")
    try:
        res = name_to_function[function_name](**args)
    except KeyError:
        return types.Content(
                role="tool",
                parts=[
                types.Part.from_function_response(
                name=function_name,
                response={"error": f"Unknown function: {function_name}"},
                )
            ],
        )
    return types.Content(
    role="tool",
    parts=[
        types.Part.from_function_response(
            name=function_name,
            response={"result": res},
        )
        ],
    )

def main():
    load_dotenv()
    try:
        api_key = os.environ.get("GEMINI_API_KEY")
    except KeyError as e:
        print(f"Error: Environment variable {e}")
    client = genai.Client(api_key=api_key)
    system_prompt = """
    You are a helpful AI coding agent.

    When a user asks a question or makes a request, make a function call plan. You can perform the following operations:
    - List files and directories
    - Read file contents
    - Execute Python files with optional arguments
    - Write or overwrite files
    All paths you provide should be relative to the working directory. You do not need to specify the working directory in your function calls as it is automatically injected for security reasons.
    """
    messages = [
        types.Content(role="user", parts=[types.Part(text=sys.argv[1])]),
    ]
    for _ in range(20):
        try:
            response = client.models.generate_content(model="gemini-2.0-flash-001", 
                                                  contents=messages, 
                                                  config=types.GenerateContentConfig(tools=[available_functions],
                                                                                     system_instruction=system_prompt))
            for candidate in response.candidates:
                messages.append(candidate.content)


            if "main.py" in sys.argv:
                print(f"User prompt: {sys.argv[1]}")
                if hasattr(response.candidates[0].content.parts[0], 'text'):
                    print(response.candidates[0].content.parts[0].text)
                if response.function_calls:
                    for function_call_part in response.function_calls:
                        function_call_result = call_function(function_call_part)
                        message = types.Content(parts = function_call_result.parts, role="user")
                        messages.append(message)
                else:
                    print("No function calls")
                    break
                metadata = response.usage_metadata
                print(f"Prompt tokens: {metadata.prompt_token_count}")
                print(f"Response tokens: {metadata.candidates_token_count}")
            else:
                print(response.text)
      
        except Exception as e:
            print(e)
            sys.exit(1)

if __name__ == "__main__":
    main()
