# --- Example Usage ---
if __name__ == "__main__":
    repo_to_audit = "https://github.com/langchain-ai/langchain" # Example public repo
    # For a private repo, you'd pass a token:
    # auth_details = {"type": "token", "value": os.getenv("GITHUB_PERSONAL_ACCESS_TOKEN")}
    auth_details = {} # Assuming public repo for this example

    initial_state = AgentState(
        repo_url=repo_to_audit,
        auth_details=auth_details
    )

    # Invoke the graph
    final_state = app.invoke(initial_state)

    print("\n--- Audit Complete! ---")
    print(f"Repository: {final_state.repo_url}")
    print(f"Final Health Score: {final_state.audit_report.health_score}/100")
    print("\nDetailed Report:\n")
    print(final_state.audit_report.final_report_text)

    # You can also inspect the full final state
    # print("\nFull Final State:")
    # print(final_state.json(indent=2))