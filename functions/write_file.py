import os

from google.genai import types

schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Write content into the file specified by the file_path, the file must be located inside the working_directory, Note that the new content will REPLACE any previous file content",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        required=["file_path", "content"],
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The path to the file to write, must be relative to the working_directory",
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="the content to write into the file",
            ),
        },
    ),
)


def write_file(working_directory: str, file_path: str, content: str) -> str:
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_dir = os.path.normpath(os.path.join(working_dir_abs, file_path))

        valid_target_dir = (
            os.path.commonpath([working_dir_abs, target_dir]) == working_dir_abs
        )
        if not valid_target_dir:
            return f"Error: Cannot open '{file_path}' as it is outside the permitted working directory"

        os.makedirs(os.path.dirname(target_dir), exist_ok=True)

        if os.path.isdir(target_dir):
            return f'Error: Cannot write to "{file_path}" as it is a directory'

        with open(target_dir, "w") as f:
            _ = f.write(content)

            return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'
    except Exception as e:
        return f"Error: {e}"
