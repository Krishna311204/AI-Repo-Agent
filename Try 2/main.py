import os
from dotenv import load_dotenv
from graph import AuditGraph

# Load environment variables
load_dotenv()

# Get API keys and tokens from environment
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

if not GITHUB_TOKEN or not GOOGLE_API_KEY:
    raise ValueError("GITHUB_TOKEN and GOOGLE_API_KEY must be set in the .env file")

def main():
    repo_url = input("Enter the GitHub repository URL: ")

    audit_graph = AuditGraph(google_api_key=GOOGLE_API_KEY)

    initial_state = audit_graph.AgentState(
        repo_url=repo_url,
        github_token=GITHUB_TOKEN
    )

    print("\n---Starting Repository Audit Workflow---")
    # Run the graph
    for s in audit_graph.app.stream(initial_state):
        if "__end__" not in s:
            print(s)
            print("---")

    final_state = audit_graph.app.invoke(initial_state)

    print("\n---Final Audit Report---")
    print(final_state["final_report"])

if __name__ == "__main__":
    main()