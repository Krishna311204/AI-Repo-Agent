from langchain_core.tools import tool
from typing import Dict
import os
from utils import clone_repository, get_repo_files_github_api, get_file_contents_local

class RepositoryTools:
    @tool
    def access_github_repo(repo_url: str, github_token: str, use_api: bool = True) -> Dict[str, str]:
        """
        Connects to a GitHub repository and extracts all files and their contents.
        Args:
            repo_url (str): The URL of the GitHub repository.
            github_token (str): Personal Access Token for GitHub API.
            use_api (bool): If True, uses GitHub API. Otherwise, clones locally.
        Returns:
            Dict[str, str]: A dictionary where keys are file paths and values are file contents.
        """
        if use_api:
            print(f"Accessing repository {repo_url} via GitHub API...")
            return get_repo_files_github_api(repo_url, github_token)
        else:
            local_path = "./temp_repo"
            print(f"Cloning repository {repo_url} to {local_path}...")
            clone_repository(repo_url, local_path)
            return get_file_contents_local(local_path)