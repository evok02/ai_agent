from .get_file_content import checker, get_path
from google.genai import types
import os
import subprocess
import signal

def run_python_file(working_directory, file_path, args = []):
    global_path = get_path(file_path)
    path_valid = checker(working_directory, file_path)
    objs = file_path.split("/")
    match path_valid:
        case True:
            if objs[-1].split(".")[-1]!= "py":
                return f'Error: "{file_path}" is not a Python file.'

            try:

                if args:
                    signal.alarm(30)
                    process_obj = subprocess.run(["python", f"{global_path}", args[0]],
                                         stdout = True, stderr = True)

                else:
                    signal.alarm(30)
                    process_obj = subprocess.run(["python", f"{global_path}"], 
                                                 stdout = True, stderr = True)

            except subprocess.CalledProcessError as cpe:
                return f"Process exited with code {cpe.returncode}"

            except Exception as e:
                return f"Error executing python file: {e}"

            return f"STDOUT: {process_obj.stdout}\nSTDERR: {process_obj.stderr}"
        case False:
            if len(objs) == 1:
                return f'Error: File "{file_path}" not found.'
            elif objs[0] not in os.listdir(get_path(working_directory)):
                return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

    
schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Runs file from specified directory. Limited to the working directory",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Relative path to the file",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                description="List of command line arguments",
                items=types.Schema(type=types.Type.STRING) 
            )
        },
    ),
)
