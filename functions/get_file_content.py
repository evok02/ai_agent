import os
from google.genai import types

def is_directory(obj):
    if os.path.isdir(obj):
        return True
    return False

def get_path(obj, working_directory = None):
    if working_directory:
        return os.path.join(os.getcwd(), working_directory, obj)
    return os.path.join(os.getcwd(), obj)

def checker(obj, file_name):
    obj_path = get_path(obj)
    if obj[-len(file_name):]== file_name:
        return True
    if is_directory(obj_path):
        list_of_content = os.listdir(obj_path)
        for i in range(len(list_of_content)):
            res = checker(f"{obj}/{list_of_content[i]}", file_name)
            if res == True:
                return True
    return False

def open_file(file):
    with open(get_path(file)) as f:
        content = f.read()
    amount_of_chars = len(content)
    if amount_of_chars > 10000:
        content = content[:10001] + (
            '[...File "{file_path}" truncated at 10000 characters]'
        )
    return content

def get_file_content(working_directory, file_path):
    match checker(working_directory, file_path):
        case True:
            file = open_file(get_path(file_path))
            return file

        case False:
            if not os.path.isfile(get_path(file_path)):
                return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
            else:
                return f'Error: File not found or is not a regular file: "{file_path}"'


def main():
    pass
main()

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Read file from specific directory and returns it content. Limited to the working directory",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Relative file path to the file",
            ),
        },
    ),
)
