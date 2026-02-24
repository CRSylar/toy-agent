import os
import subprocess

from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="runs the python file at file_path, passing it the arguments in args. the file must be anywhere inside the working_directory, must end with .py extension, the output of the command is then returned formatted like: 'STDOUT:<command output>' 'STDERR: <command error (if any)>'. Note: the file will be executed using python3.13",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        required=["file_path"],
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The path to the file to execute, must be relative to the working_directory and must be a valid python file",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                example=["arg1", "arg2"],
                description="the list of arguments to be passed to the python file as command",
                items=types.Schema(
                    type=types.Type.STRING,
                    example="arg1",
                    description="the single argument to pass"
                    )
            ),
        },
    ),
)


def run_python_file(
    working_directory: str, file_path: str, args: list[str] | None = None
):
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_dir = os.path.normpath(os.path.join(working_dir_abs, file_path))

        valid_target_dir = (
            os.path.commonpath([working_dir_abs, target_dir]) == working_dir_abs
        )
        if not valid_target_dir:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

        if not os.path.isfile(target_dir):
            return f'Error: "{file_path}" does not exist or is not a regular file'

        if not file_path.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file'

        command: list[str] = ["python3.13", target_dir]
        if args is not None:
            for arg in args:
                command.extend(arg)

        result = subprocess.run(
            args=command,
            text=True,
            timeout=30,
            capture_output=True,
            cwd=working_directory,
        )

        output: list[str] = []
        if result.returncode != 0:
            output.extend(f"Process exited with code {result.returncode}")
        if len(result.stdout) == 0 and len(result.stderr) == 0:
            output.extend("No output produced")
        output.extend(f"STDOUT: {result.stdout}")
        output.extend(f"STDERR: {result.stderr}")

        return "".join(output)
    except Exception as e:
        return f"Error: {e}"
