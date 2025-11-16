from .get_file_content import checker, get_path 
from google.genai import types
import os
def write(file, content):
    with open(file, "w") as f:
        f.write(content)

def write_file(working_directory, file_path, content):
    global_path = get_path(file_path)
    path_validity = checker(working_directory, file_path)
    match path_validity:
        case True:
            write(global_path, content)
        case False:
            objs = file_path.split("/")
            if len(objs) == 1:
                write(global_path, content)
            elif objs[0] in os.listdir(get_path(working_directory)):
                write(global_path, content)
            else:
                return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'
    return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'


    
schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Overwrited file in a specific directory. Limited to the working directory",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Relative path to the working directory of file",
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="Content that should be written inside the file"
            )
        },
    ),
)


