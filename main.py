import argparse
import os
import sys
from http.client import responses

from dotenv import load_dotenv
from google import genai
from google.genai import types

from functions.call_function import available_functions, call_function
from system.prompts import system_prompt


def main():
    _ = load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    if api_key is None:
        raise RuntimeError("Api key not found!")
    client = genai.Client(api_key=api_key)
    parser = argparse.ArgumentParser(description="Chatbot")
    _ = parser.add_argument("user_prompt", type=str, help="User prompt")
    _ = parser.add_argument(
        "--verbose", action="store_true", help="Enable verbose output"
    )

    args = parser.parse_args()

    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]

    if args.verbose:
        print(f"User prompt: {args.user_prompt}")

    for _ in range(20):
        try:
            final_res = generate_content(client, messages, args.verbose)
            if final_res:
                print("Final response:")
                print(final_res)
                return
        except Exception as e:
            print(f"Error in generate_content: {e}")

    print("Maximum iterations (20) reached")
    sys.exit(1)


def generate_content(client, messages, verbose):
    res = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=messages,
        config=types.GenerateContentConfig(
            system_instruction=system_prompt,
            temperature=0,
            tools=[available_functions],
        ),
    )

    if not res.usage_metadata:
        raise RuntimeError("Gemini API response appears to be malformed")

    candidates = res.candidates
    if candidates is not None:
        for c in candidates:
            if c.content is not None:
                messages.append(c.content)

    if verbose:
        print(f"Prompt tokens: {res.usage_metadata.prompt_token_count}")
        print(f"Response tokens: {res.usage_metadata.candidates_token_count}")

    if not res.function_calls:
        return res.text

    function_results = []
    for fc in res.function_calls:
        print(f"Calling function: {fc.name}({fc.args})")
        fn_result = call_function(fc, verbose=verbose)

        if fn_result.parts is None or len(fn_result.parts) == 0:
            raise Exception("parts should not be empty")
        if fn_result.parts[0].function_response is None:
            raise Exception("function_response should never be None")
        if fn_result.parts[0].function_response.response is None:
            raise Exception("response should never be None")
        if verbose:
            print(f"-> {fn_result.parts[0].function_response.response}")
        function_results.append(fn_result.parts[0])
    messages.append(types.Content(role="user", parts=function_results))


main()
