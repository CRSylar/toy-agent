import os
from google.genai import types

schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in a specified directory relative to the working directory, providing file size and directory status",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="Directory path to list files from, relative to the working directory (default is the working directory itself)",
            ),
        },
    ),
)


def traverse_dir(dir: str, info: list[str]):
    for entry in os.listdir(dir):
        file_path = os.path.join(dir, entry)
        row = f"- {entry}: file_size={os.path.getsize(file_path)}, is_dir="
        if os.path.isfile(file_path):
            info.append(f"{row}False")
        else:
            info.append(f"{row}True")
            _ = traverse_dir(file_path, info=info)

    return info


def get_files_info(working_directory: str, directory: str = "."):
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_dir = os.path.normpath(os.path.join(working_dir_abs, directory))
        if not os.path.isdir(target_dir):
            return f'Error: "{target_dir}" is not a directory'

        valid_target_dir = (
            os.path.commonpath([working_dir_abs, target_dir]) == working_dir_abs
        )

        if not valid_target_dir:
            return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'

        info = traverse_dir(target_dir, [])
        return "\n".join(info)
    except Exception as e:
        return f"Error: {e}"
