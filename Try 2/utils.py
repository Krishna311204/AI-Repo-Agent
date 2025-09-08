import os
import subprocess
import base64
from github import Github

def clone_repository(repo_url: str, local_path: str):
    """Clones a GitHub repository to a local path."""
    if os.path.exists(local_path):
        print(f"Directory {local_path} already exists. Skipping clone.")
        return

    try:
        subprocess.run(["git", "clone", repo_url, local_path], check=True)
        print(f"Repository cloned to {local_path}")
    except subprocess.CalledProcessError as e:
        print(f"Error cloning repository: {e}")
        raise

def get_repo_files_github_api(repo_url: str, github_token: str) -> dict:
    """
    Fetches all files and their contents from a GitHub repository using the GitHub API.
    Returns a dictionary where keys are file paths and values are file contents.
    """
    g = Github(github_token)
    owner, repo_name = repo_url.split('/')[-2:]
    repo = g.get_user(owner).get_repo(repo_name)
    
    files = {}
    contents = repo.get_contents("")
    while contents:
        file_content = contents.pop(0)
        if file_content.type == "dir":
            contents.extend(repo.get_contents(file_content.path))
        else:
            try:
                decoded_content = base64.b64decode(file_content.content).decode('utf-8')
                files[file_content.path] = decoded_content
            except Exception as e:
                print(f"Could not decode file {file_content.path}: {e}")
                files[file_content.path] = "" # Store empty content or handle error as needed
    return files

def get_file_contents_local(local_path: str) -> dict:
    """
    Reads all files and their contents from a local directory.
    Returns a dictionary where keys are file paths and values are file contents.
    """
    files = {}
    for root, _, filenames in os.walk(local_path):
        for filename in filenames:
            file_path = os.path.join(root, filename)
            relative_path = os.path.relpath(file_path, local_path)
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    files[relative_path] = f.read()
            except Exception as e:
                print(f"Could not read file {file_path}: {e}")
                files[relative_path] = "" # Store empty content or handle error as needed
    return files