import os

from google.genai import types

from config import MAX_READ_BYTE

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Print the content of the target file, that must be placed somewhere inside the working directory ( can be nested ), if the content is very large the file get's truncated, the default MAX_READ_BYTE is 10000 bytes",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        required=["file_path"],
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The path to the file to read, must be relative to the working_directory",
            ),
        },
    ),
)


def get_file_content(working_directory: str, file_path: str) -> str:
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_dir = os.path.normpath(os.path.join(working_dir_abs, file_path))

        valid_target_dir = (
            os.path.commonpath([working_dir_abs, target_dir]) == working_dir_abs
        )
        if not valid_target_dir:
            return f"Error: Cannot read '{file_path}' as it is outside the permitted working directory"

        if not os.path.isfile(target_dir):
            return f'Error: File not found or is not a regular file: "{file_path}"'

        with open(target_dir, "r") as f:
            file_content_str = f.read(MAX_READ_BYTE)

            if len(file_content_str) == MAX_READ_BYTE:
                if f.read(1):
                    file_content_str += f"[...File '{file_path}' truncated at  {MAX_READ_BYTE} characters]"
            return file_content_str
    except Exception as e:
        return f"Error: {e}"
