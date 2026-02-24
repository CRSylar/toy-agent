from types import FunctionType
from google.genai import types
from .get_file_content import get_file_content, schema_get_file_content
from .get_files_info import get_files_info, schema_get_files_info
from .write_file import schema_write_file, write_file
from .run_python_file import run_python_file, schema_run_python_file

function_map: dict[str, FunctionType] = {
    "get_file_content": get_file_content,
    "get_files_info": get_files_info,
    "write_file": write_file,
    "run_python_file": run_python_file,
}

available_functions = types.Tool(
    function_declarations=[
        schema_get_files_info,
        schema_get_file_content,
        schema_run_python_file,
        schema_write_file,
    ]
)


def call_function(fn_call: types.FunctionCall, verbose: bool = False):
    if verbose:
        print(f"Calling function: {fn_call.name}({fn_call.args})")
    else:
        print(f" - Calling function: {fn_call.name}")

    fn_name = fn_call.name or ""
    if fn_name not in function_map:
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=fn_name,
                    response={"error": f"Unknown function: {fn_name}"},
                )
            ],
        )
    args = dict(fn_call.args) if fn_call.args else {}
    args["working_directory"] = "./calculator"

    # call the function
    result = function_map[fn_name](**args)

    return types.Content(
        role="tool",
        parts=[
            types.Part.from_function_response(name=fn_name, response={"result": result})
        ],
    )
