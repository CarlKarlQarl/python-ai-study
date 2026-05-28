import os
from config import MAX_CHARS
from google.genai import types

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Opens a file, reads the files contents, and then returns the contents.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        required=["file_path"],
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="File path of the file to be read, relative to the working directory (default is the working directory itself)",
            ),
        },
    ),
)

def get_file_content(working_directory, file_path):
    try:
        abs_working_path = os.path.abspath(working_directory)
        target_file = os.path.normpath(os.path.join(abs_working_path, file_path))

        valid_target = os.path.commonpath([abs_working_path, target_file]) == abs_working_path
        if not os.path.isfile(target_file):
            return f'Error: File not found or is not a regular file: "{target_file}"'
        
        if not valid_target:
            return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
        
    except Exception as e:
        return f"Error: {e}"
    
    try:
        open_file = open(target_file, "r")
        content = open_file.read(MAX_CHARS)
        # After reading the first MAX_CHARS...
        if open_file.read(1):
            content += f'[...File "{file_path}" truncated at {MAX_CHARS} characters]'
        return content
    except Exception as e:
        return f'Error reading file "{file_path}": {e}'
    finally:
        open_file.close()