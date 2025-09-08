def agent_5_solution_reporting(state: AgentState) -> AgentState:
    print("---Agent 5: Solution & Reporting Agent---")

    if not state.audit_report or not state.audit_report.detailed_issues:
        state.audit_report.final_report_text = "No issues found. Repository is healthy!"
        print("No issues, generating a clean report.")
        return state

    suggested_fixes = []
    # Generate specific suggestions for each issue using LLM if not already provided
    for issue in state.audit_report.detailed_issues:
        if isinstance(issue, CodeIssue):
            if not issue.suggestion:
                prompt = ChatPromptTemplate.from_messages([
                    ("system", "As an expert developer, provide a concise, actionable solution for the following code issue:"),
                    ("user", "Issue in {file} (Line {line} - {severity}): {description}\n\nSuggested fix:")
                ])
                chain = prompt | llm
                try:
                    fix = chain.invoke({
                        "file": issue.file,
                        "line": issue.line or 'N/A',
                        "severity": issue.severity,
                        "description": issue.description
                    }).content
                    issue.suggestion = fix
                except Exception as e:
                    print(f"Error generating fix for code issue: {e}")
                    issue.suggestion = "Could not generate automated fix."
            suggested_fixes.append(f"- {issue.description} (File: {issue.file}): {issue.suggestion}")

        elif isinstance(issue, DirectoryFinding):
            if not issue.suggestion:
                prompt = ChatPromptTemplate.from_messages([
                    ("system", "As an expert on repository security and best practices, provide a concise, actionable solution for the following finding:"),
                    ("user", "Finding in {path} ({type}): {description}\n\nSuggested fix:")
                ])
                chain = prompt | llm
                try:
                    fix = chain.invoke({
                        "path": issue.path,
                        "type": issue.type,
                        "description": issue.description
                    }).content
                    issue.suggestion = fix
                except Exception as e:
                    print(f"Error generating fix for directory finding: {e}")
                    issue.suggestion = "Could not generate automated fix."
            suggested_fixes.append(f"- {issue.description} (Path: {issue.path}): {issue.suggestion}")

    state.audit_report.suggested_fixes = suggested_fixes

    # --- Compile Final Human-Readable Report ---
    report_parts = [
        f"# GitHub Repository Audit Report\n",
        f"## Repository Health Score: {state.audit_report.health_score or 'N/A'}/100\n",
        "## Summary of Key Issues:\n"
    ]
    report_parts.extend([f"* {s}" for s in state.audit_report.summary_bullet_points])
    report_parts.append("\n## Detailed Issues and Suggested Fixes:\n")

    for i, issue in enumerate(state.audit_report.detailed_issues):
        report_parts.append(f"### Issue {i+1}: {'Code Issue' if isinstance(issue, CodeIssue) else 'Directory/Config Finding'}")
        report_parts.append(f"- **Description**: {issue.description}")
        if isinstance(issue, CodeIssue):
            report_parts.append(f"- **File**: `{issue.file}`")
            if issue.line: report_parts.append(f"- **Line**: {issue.line}")
            report_parts.append(f"- **Severity**: {issue.severity.capitalize()}")
        elif isinstance(issue, DirectoryFinding):
            report_parts.append(f"- **Path**: `{issue.path}`")
            report_parts.append(f"- **Type**: {issue.type.replace('_', ' ').title()}")
        report_parts.append(f"- **Suggested Fix**: {issue.suggestion or 'No specific suggestion generated.'}\n")

    state.audit_report.final_report_text = "\n".join(report_parts)

    # --- Placeholder for sending/storing the report ---
    # In a real application, you'd integrate with an email client (e.g., smtplib)
    # or a reporting dashboard.
    print("\n--- Final Audit Report Generated ---")
    print(state.audit_report.final_report_text)
    # Example: send_email(to="audit_team@example.com", subject="Repo Audit", body=state.audit_report.final_report_text)
    # Example: save_report_to_db(state.audit_report)

    return state