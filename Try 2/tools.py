from langchain_core.tools import tool
from typing import Any, Dict, List
from utils import (
    clone_repository,
    get_repo_files_github_api,
    get_file_contents_local,
    chunk_repository_files,
)


def fetch_repository_files(repo_url: str, github_token: str, use_api: bool = True) -> List[Dict[str, Any]]:
    """
    Helper that retrieves repository contents (via API or local clone) and returns chunked files.
    """
    if use_api:
        print(f"Accessing repository {repo_url} via GitHub API...")
        files = get_repo_files_github_api(repo_url, github_token)
    else:
        local_path = "./temp_repo"
        print(f"Cloning repository {repo_url} to {local_path}...")
        clone_repository(repo_url, local_path)
        files = get_file_contents_local(local_path)

    return chunk_repository_files(files)


class RepositoryTools:
    @tool
    def access_github_repo(repo_url: str, github_token: str, use_api: bool = True) -> List[Dict[str, Any]]:
        """
        Connects to a GitHub repository and extracts all files and their contents as chunked payloads.
        """
        return fetch_repository_files(repo_url, github_token, use_api)