import os
import datetime
from collections import defaultdict
import pickle
import re
def get_item_by_file_name(file_name, save_doc_file_list):
    """
    Retrieve an item from save_doc_file_list by file_name.
    
    :param file_name: The name of the file to search for.
    :param save_doc_file_list: The list of documents.
    :return: The item with the matching file_name, or None if not found.
    """
    for item in save_doc_file_list:
        if item['file_name'] == file_name:
            return item
    return None

def save_item(item, save_doc_file_list):
    """
    Save an item to save_doc_file_list. If an item with the same file_name exists, update it.
    
    :param item: The item to save.
    :param save_doc_file_list: The list of documents.
    """
    for i, existing_item in enumerate(save_doc_file_list):
        if existing_item['file_name'] == item['file_name']:
            save_doc_file_list[i] = item
            return
    save_doc_file_list.append(item)

def save_object(obj, file_name, file_path="./docs"):
    """
    Serializes and saves an object to a file.

    Args:
        obj (any): The Python object to save.
        file_path (str): The path of the directory where the file will be saved.
        file_name (str): The name of the file to save.

    Returns:
        str: The full path of the saved file.
    """
    # Ensure the directory exists
    if not os.path.exists(file_path):
        os.makedirs(file_path)

    # Construct the full path for the file
    full_path = os.path.join(file_path, file_name)

    # Save the object using pickle
    with open(full_path, 'wb') as file:
        pickle.dump(obj, file)

    return full_path

def load_object(file_name, file_path="./docs"):
    """
    Loads and deserializes an object from a file.

    Args:
        file_name (str): The name of the file to load.
        file_path (str): The path of the directory where the file is located.

    Returns:
        any: The deserialized Python object, or None if the file does not exist or cannot be read.
    """
    # Construct the full path
    full_path = os.path.join(file_path, file_name)

    # Check if the file exists
    if not os.path.exists(full_path):
        print(f"The file '{full_path}' does not exist.")
        return None

    try:
        # Load the object using pickle
        with open(full_path, 'rb') as file:
            return pickle.load(file)
    except (pickle.UnpicklingError, IOError, EOFError) as e:
        print(f"Error reading the file '{full_path}': {e}")
        return None


def extract_text_between_backticks(input_string):
    """
    Extracts text between the first and second occurrences of ``` in the input string.
    If there are fewer than two ``` sequences, removes all ``` from the string.
    Additionally, removes everything before the first newline character (inclusive).

    Args:
        input_string (str): The input string to process.

    Returns:
        str: Extracted text after processing.
    """
    # Split by ``` and check for two or more occurrences
    split_parts = input_string.split('```')

    if len(split_parts) > 2:
        # Extract text between the first and second ``` occurrences
        result = split_parts[1]
    else:
        # Remove all ``` if there are fewer than two occurrences
        result = input_string.replace('```', '')

    # Remove text before and including the first newline character
    if '\n' in result:
        result = result.split('\n', 1)[1]

    return result


def categorize_files(file_list, compare_list):
    """
    Categorizes files into 'new_file' and 'update_file' based on their presence in the original file list.

    Args:
        file_list (list): List of existing files.
        compare_list (list): List of files to compare against.

    Returns:
        dict: A dictionary with keys 'new_file' and 'update_file'.
    """
    # Convert file_list to a set for faster lookup
    existing_files = set(file_list)

    # Categorize files
    result = {
        'new_file': [],
        'update_file': []
    }
    for file in compare_list:
        if file in existing_files:
            result['update_file'].append(file)
        else:
            result['new_file'].append(file)
    
    return result

def sanitize_filename(filename):
    # Windows와 Linux에서 모두 사용할 수 없는 파일명 문자 제거 및 공백을 "_"로 치환
    sanitized = re.sub(r'[<>:"/\\|?* ]', '_', filename)
    return sanitized

def is_pass_source(input_string, max_length=10):
    """
    Checks if the input string contains "pass" and its length is less than the specified max_length.

    Args:
        input_string (str): The string to check.
        max_length (int, optional): The maximum allowed length for the string. Default is 10.

    Returns:
        bool: True if the string contains "pass" and its length is less than max_length, False otherwise.
    """
    return "pass" in input_string and len(input_string) < max_length


def write_source_file(file_path, content, append=True):
    """
    Creates a new source file with the given content at the specified path.
    Ensures intermediate directories are created if they don't exist.
    If a directory is provided instead of a file path, only the directory is created.

    Args:
        file_path (str): The full path to the file (including directories).
        content (str): The content to write to the file.
        append (bool): If True, appends to the file if it exists. If False, overwrites the file.

    Returns:
        None
    """
    # Check if the file_path is a directory
    if os.path.isdir(file_path):
        if not os.path.exists(file_path):
            os.makedirs(file_path)
        print(f"The path '{file_path}' is a directory. Directory created if it did not exist.")
        return

    # Extract directory path from the full file path
    directory = os.path.dirname(file_path)

    # Create directories if they don't exist
    if directory and not os.path.exists(directory):
        os.makedirs(directory)
    
    # Determine file mode based on append flag
    mode = 'a' if append else 'w'

    # Write content to the file
    with open(file_path, mode, encoding='utf-8') as file:
        file.write(content)


        
def group_py_files_by_directory(py_file_paths):
    """
    Groups .py files by their directories and returns a compact string representation.

    Args:
        py_file_paths (list): A list of full paths to .py files.

    Returns:
        str: A compact string representation of grouped .py files by directory.
    """
    # Group files by directory
    grouped_files = defaultdict(list)
    for file_path in py_file_paths:
        directory, file_name = os.path.split(file_path)
        grouped_files[directory].append(file_name)
    
    # Create compact string representation
    result = []
    for directory, files in grouped_files.items():
        # Combine directory with comma-separated file names
        result.append(f"{directory}/({', '.join(files)})")
    
    return "\n".join(result)


def get_all_py_files(directory_path):
    """
    Returns a list of all .py files in the given directory and its subdirectories.

    Args:
        directory_path (str): The full path to the directory to scan.

    Returns:
        list: A list of full paths to all .py files in the directory and its subdirectories.
    """
    if not os.path.isabs(directory_path):
        raise ValueError("The directory path must be an absolute path.")

    if not os.path.exists(directory_path):
        raise FileNotFoundError(f"The directory '{directory_path}' does not exist.")

    py_files = []
    for root, _, files in os.walk(directory_path):
        for file in files:
            if file.endswith('.py'):
                py_files.append(os.path.join(root, file))
    return py_files

def get_all_source_files(directory_path, extensions=None, ignore_list=None):
    """
    특정 디렉토리와 하위 디렉토리에서 소스 파일 목록을 반환
    :param directory_path: 절대 경로의 디렉토리
    :param extensions: 검색할 파일 확장자 목록 (예: ['.py', '.java'])
    :param ignore_list: 제외할 하위 디렉토리 목록 (절대 경로로)
    :return: 파일 목록 (절대 경로로 작성된 리스트)
    """
    if extensions is None:
        extensions = [
            '.py', '.js', '.ts', '.jsx', '.tsx', '.java', '.kt', '.dart', '.php', '.rb', '.go', '.cpp', '.c', '.cs',
            '.h', '.hpp', '.swift', '.rs', '.m', '.mm', '.pl', '.pm', '.sh', '.bat', '.ps1', '.lua', '.r', '.sql',
            '.groovy', '.scala', '.erl', '.ex', '.exs', '.clj', '.cljs', '.coffee', '.vb', '.vbs', '.asm', '.f', '.f90',
            '.html', '.htm', '.css', '.scss', '.sass', '.less', '.xml', '.xhtml', '.json', '.yml', '.yaml',
            '.ipynb', '.rmd', '.stata', '.sas', '.do', '.m', '.mlx', '.julia', '.ini', '.conf', '.cfg', '.toml',
            '.env', '.md', '.markdown', '.gradle', '.cmake', '.am', '.build', '.tex', '.bib', '.sql', '.csv', '.tsv'
        ]
    if ignore_list is None:
        ignore_list = []

    source_files = []
    directory_path = os.path.abspath(directory_path)

    # 디렉토리 순회
    for root, dirs, files in os.walk(directory_path):
        # ignore_list에 포함된 디렉토리를 탐색 목록에서 제외
        dirs[:] = [d for d in dirs if os.path.join(root, d) not in ignore_list]

        for file in files:
            # 확장자 필터링
            if not extensions or any(file.endswith(ext) for ext in extensions):
                source_files.append(os.path.join(root, file))

    return source_files


def read_file_to_string(file_path):
    """
    Reads the content of a file and returns it as a string.

    Args:
        file_path (str): The absolute path of the file to read.

    Returns:
        str: The content of the file as a string.

    Raises:
        FileNotFoundError: If the file does not exist.
        ValueError: If the file path is not an absolute path.
    """

    # Check if the file exists
    if not os.path.exists(file_path):
        return None

    # Read and return the content of the file
    with open(file_path, 'r', encoding='utf-8') as file:
        return file.read()

def save_to_log_file(content, directory="./logs"):
    """
    Saves the given content to a timestamped .txt file.

    Args:
        content (str or any): The content to save in the file. Non-string content will be converted to string.
        directory (str, optional): The directory where the log file will be saved. Default is './logs'.

    Returns:
        str: The full path of the created log file.
    """
    import os

    # Ensure the directory exists
    if not os.path.exists(directory):
        os.makedirs(directory)

    # Create a timestamped filename
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    file_path = os.path.join(directory, f"log_{timestamp}.txt")

    # Write content to the file
    with open(file_path, 'w', encoding='utf-8') as file:
        file.write(str(content))

    return file_path
