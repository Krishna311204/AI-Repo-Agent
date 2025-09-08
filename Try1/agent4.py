def agent_4_summarizer_scorer(state: AgentState) -> AgentState:
    print("---Agent 4: Summarizer & Health Scorer---")

    all_issues = []
    if state.code_issues:
        all_issues.extend(state.code_issues)
    if state.directory_findings:
        all_issues.extend(state.directory_findings)

    if not all_issues:
        state.audit_report.health_score = 100
        state.audit_report.summary_bullet_points = ["No major issues found. Repository appears healthy."]
        state.audit_report.detailed_issues = []
        print("No issues found. Health Score: 100%")
        return state

    # --- Calculate Health Score ---
    # Simple scoring logic: Penalize based on severity and number of issues.
    # This can be made more sophisticated.
    score = 100
    severity_weights = {"error": 10, "warning": 5, "info": 1, "sensitive_file": 15, "config_error": 8}
    for issue in all_issues:
        issue_type = issue.severity if isinstance(issue, CodeIssue) else issue.type
        score -= severity_weights.get(issue_type, 5) # Default penalty if type not found
    state.audit_report.health_score = max(0, score) # Ensure score doesn't go below 0

    # --- Summarize Key Problems using LLM ---
    issue_descriptions = [f"- {issue.description} (File: {getattr(issue, 'file', issue.path)})" for issue in all_issues]
    issues_text = "\n".join(issue_descriptions[:20]) # Limit to top 20 for prompt length

    prompt = ChatPromptTemplate.from_messages([
        ("system", """You are an expert auditor. Review the following list of issues found in a GitHub repository.
        Generate 3-5 concise bullet points summarizing the most critical problems.
        Return a JSON object with a single key 'summary_points' which is a list of strings.
        {format_instructions}
        """),
        ("user", "Issues:\n{issues_text}")
    ])

    parser = JsonOutputParser(pydantic_object=Dict[str, List[str]])
    chain = prompt | llm | parser

    try:
        summary_response = chain.invoke({
            "issues_text": issues_text,
            "format_instructions": parser.get_format_instructions()
        })
        state.audit_report.summary_bullet_points = summary_response.get("summary_points", [])
    except Exception as e:
        print(f"Error summarizing issues: {e}")
        state.audit_report.summary_bullet_points = ["Failed to generate detailed summary due to LLM error."]

    state.audit_report.detailed_issues = all_issues # Store all issues for reporting
    print(f"Health Score: {state.audit_report.health_score}%. Summarized {len(all_issues)} issues.")
    return state