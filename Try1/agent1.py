import git
import os
import shutil

# This will be a "tool" or an internal function called by Agent 1's logic
def clone_and_extract_files(repo_url: str, auth_details: Dict[str, str]) -> List[FileContent]:
    temp_dir = "./temp_repo_clone"
    if os.path.exists(temp_dir):
        shutil.rmtree(temp_dir) # Clean up previous clones

    try:
        # Handle authentication if needed (e.g., for private repos)
        # For simplicity, this example assumes public repo or token configured in git client
        # For private repos, you'd typically embed token in URL or use git config
        # Example for private repo with token:
        # if auth_details.get("type") == "token":
        #    repo_url = repo_url.replace("https://github.com/", f"https://{auth_details['value']}@github.com/")

        git.Repo.clone_from(repo_url, temp_dir)

        extracted_data = []
        for root, _, files in os.walk(temp_dir):
            for file in files:
                filepath = os.path.join(root, file)
                # Exclude binary files or extremely large files
                if "venv" in filepath or ".git" in filepath or os.path.getsize(filepath) > 1024 * 1024 * 5: # 5MB limit
                    continue
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        content = f.read()
                    relative_filepath = os.path.relpath(filepath, temp_dir)
                    extracted_data.append(FileContent(filename=relative_filepath, content=content))
                except UnicodeDecodeError:
                    # Skip binary files that can't be read as text
                    pass
        return extracted_data
    except Exception as e:
        print(f"Error cloning or extracting: {e}")
        return []
    finally:
        if os.path.exists(temp_dir):
            shutil.rmtree(temp_dir)


def agent_1_repository_access(state: AgentState) -> AgentState:
    print("---Agent 1: Repository Access & File Extractor---")
    extracted_files = clone_and_extract_files(state.repo_url, state.auth_details)
    state.extracted_files = extracted_files
    print(f"Extracted {len(extracted_files)} files.")
    return state