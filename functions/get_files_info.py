from google.genai import types
import os

def get_files_info(working_directory, directory="."):
    current_dir_list = os.listdir(os.getcwd() + "/" + working_directory)
    current_dir_list.append(".")

    try:
        path = os.path.join(os.getcwd(), working_directory, directory)
        os.lstat(path)
        if not directory in current_dir_list:
            return f'Error: Cannot list "{path}" as it is outside the permitted working directory'    
        if not os.path.isdir(path):
            return f"Error: {path} is not a directory"
    except FileNotFoundError:
        return f"File path doesnt exist"
    except Exception as e:
        return f"{e}"
    
    result = ""

    for doc in os.listdir(path):
        size = os.path.getsize(path + f"/{doc}")
        is_dir = os.path.isdir(path + f"/{doc}")
        result = result + f"- {doc}: file_size={size} bytes, is_dir={is_dir}\n"

    return result

schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in the specified directory along with their sizes, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="The directory to list files from, relative to the working directory. If not provided, lists files in the working directory itself.",
            ),
        },
    ),
)
