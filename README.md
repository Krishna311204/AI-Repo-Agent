## Repository Audit Agent

This workspace contains two experimental agent workflows (`Try1/` and `Try 2/`) for auditing GitHub repositories with multi-agent LangGraph pipelines. The current recommended implementation lives in `Try 2/`, which orchestrates five specialized agents to capture repository contents, inspect syntax and structure, summarize key issues, and persist a detailed report.

### Features
- **Automated Repository Ingestion:** Pulls files via the GitHub API (or optional local clone) and chunks large sources to stay within LLM context limits.
- **Dedicated Validators:** Separate agents flag syntax problems, insecure patterns, and directory/configuration issues.
- **Health Scoring & Summaries:** Aggregates findings into a repository health score, concise summaries, and actionable improvements.
- **Report Generation:** Persists a full text report (`repo_audit_report.txt`) containing summaries, errors, structural concerns, and remediation ideas.

### Prerequisites
- Python 3.10+
- Git
- A `.env` file at the repository root containing:
  ```
  GITHUB_TOKEN=your_personal_access_token
  GOOGLE_API_KEY=your_gemini_key
  ```

### Installation
```bash
pip install -r requirements.txt  # ensure dependencies such as langchain, langgraph, langchain-google-genai, PyGithub, python-dotenv
```

> If `requirements.txt` is missing, install the libraries manually based on `Try 2/` imports.

### Running the Audit Workflow (Try 2)
```bash
cd "Try 2"
python main.py
```
1. Enter the GitHub repository URL when prompted.
2. The LangGraph workflow streams progress for each agent.
3. On completion, review `repo_audit_report.txt` for the full summary, noted issues, and suggested improvements.

### Customization Tips
- Adjust chunk sizing or overlaps in `Try 2/utils.py` (`chunk_repository_files`) to balance context limits vs. detail.
- Modify prompts or add tools in `Try 2/agents.py` to incorporate new checks (e.g., dependency audits, test coverage estimates).
- Extend the workflow in `Try 2/graph.py` for additional agent nodes (e.g., security scan, dependency review) or branching logic.

### Troubleshooting
- **Missing API keys**: Ensure `.env` is populated; `main.py` raises when keys are absent.
- **GitHub rate limits**: Use tokens with sufficient scopes or switch to `use_api=False` to clone repositories locally.
- **Large repos**: Increase chunk overlap or reduce chunk size if the summaries miss context; the chunking helper is centralized in `utils.py`.

### Support & Contributions
Feel free to extend the agents, add new tools, or integrate other LLM providers. Open issues or PRs with detailed descriptions of the improvement, tests, and expected outcomes.

