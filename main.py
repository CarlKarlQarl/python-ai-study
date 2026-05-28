import os
import argparse
from dotenv import load_dotenv
from google import genai
from google.genai import types
from prompts import system_prompt
from functions.call_function import available_functions
from functions.call_function import call_function

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")
if api_key == None:
    raise RuntimeError("the api key did not load, was not found, or some other wack shit happened")

client = genai.Client(api_key=api_key)

parser = argparse.ArgumentParser(description="Chatbot")
parser.add_argument("user_prompt", type=str, help="User prompt")
parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
args = parser.parse_args()

messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]
function_results = []

def main():
    print("Hello from python-ai-study!")
    ai_call(client, messages, args.verbose)

def ai_call(client, request, verbose):

    response = None
    for _ in range(20):
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=request,
            config=types.GenerateContentConfig(tools=[available_functions], system_instruction=system_prompt)
        )

        if response.candidates:
            for candidate in response.candidates:
                request.append(candidate.content)


        if response.usage_metadata == None:
            raise RuntimeError("no response found so the API call failed, or some such shit")
        
        if verbose:
            print("User prompt: ", request[0].parts[0].text)
            print("Prompt tokens: ", response.usage_metadata.prompt_token_count)
            print("Response tokens: ", response.usage_metadata.candidates_token_count)

        if response.function_calls != None:
            for function_call in response.function_calls:
                function_call_result = call_function(function_call, verbose)

                if function_call_result.parts == None:
                    raise Exception("function_call_result.parts is empty, panic")

                if function_call_result.parts[0].function_response == None:
                    raise Exception("function_call_result.parts[0].function_response is empty, panic")
                
                if function_call_result.parts[0].function_response.response == None:
                    raise Exception("function_call_result.parts[0].function_response.response is empty, panic")

                if verbose:
                    print(f"-> {function_call_result.parts[0].function_response.response}")

                function_results.append(function_call_result.parts[0])
                messages.append(types.Content(role="user", parts=function_results))
        else:
            print("Response:")
            print(response.text)
            return
        
    print("Max iterations hit, exiting with error code 1")
    exit(1)

if __name__ == "__main__":
    main()
