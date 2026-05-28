import os
import subprocess
from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Executes a specificed python file, and provides any required parameters.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        required=["file_path"],
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="File path of the file to execute, relative to the working directory (default is the working directory itself)",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                description="Contains parameters to be executed with the python file, if provided.",
                items=types.Schema(
                    type=types.Type.STRING,
                    description="String parameters within the args array, if provided."
                )
            ),
        },
    ),
)

def run_python_file(working_directory, file_path, args=None):
    try:
        abs_working_path = os.path.abspath(working_directory)
        target_file = os.path.normpath(os.path.join(abs_working_path, file_path))
        valid_target = os.path.commonpath([abs_working_path, target_file]) == abs_working_path

        if not valid_target:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        
        if not os.path.exists(target_file) or not os.path.isfile(target_file):
            return f'Error: "{file_path}" does not exist or is not a regular file'
        
        if not target_file.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file'
    
    except Exception as e:
        return f"Error: {e}"

    try:
        command = ["python", target_file]
        if args != None:
            command.extend(args)

        processed_command = subprocess.run(
            command, 
            cwd=abs_working_path, 
            capture_output=True, 
            text=True,
            timeout=30
        )

        return (
            (f"Process exited with code {processed_command.returncode}" if processed_command.returncode != 0 else "") +
            (f"STDOUT: {processed_command.stdout}" if processed_command.stdout != "" else "") +
            (f"STDERR: {processed_command.stderr}" if processed_command.stderr != "" else "") +
            ("No output produced" if processed_command.stdout == "" and processed_command.stderr == "" else "")

        )

    except:
        return f"Error: executing Python file: {e}"