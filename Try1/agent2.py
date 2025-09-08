def agent_2_syntax_validator(state: AgentState) -> AgentState:
    print("---Agent 2: Syntax & Code Validator---")
    if not state.extracted_files:
        print("No files to validate.")
        return state

    code_issues: List[CodeIssue] = []
    parser = JsonOutputParser(pydantic_object=List[CodeIssue])

    # Iterate through each file
    for file_data in state.extracted_files:
        # Skip non-code files for this agent
        if not (file_data.filename.endswith(('.py', '.js', '.ts', '.java', '.go', '.rb', '.php', '.cpp', '.c', '.cs'))):
            continue

        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an expert code auditor. Review the provided code snippet for syntax errors, missing imports, bad coding practices (e.g., unused variables, poor formatting), and potential security vulnerabilities.
            Return a JSON list of issues. If no issues, return an empty list.
            {format_instructions}
            """),
            ("user", "File: {filename}\n\nCode:\n{code}")
        ])

        # Create a specific chain for this agent's LLM interaction
        chain = prompt | llm | parser

        try:
            # Pass format instructions for PydanticOutputParser
            response = chain.invoke({
                "filename": file_data.filename,
                "code": file_data.content,
                "format_instructions": parser.get_format_instructions()
            })
            code_issues.extend(response)
        except Exception as e:
            print(f"Error validating {file_data.filename}: {e}")
            # Optionally, add a generic issue if LLM fails
            code_issues.append(CodeIssue(
                file=file_data.filename,
                severity="error",
                description=f"LLM failed to process file: {e}"
            ))

    state.code_issues = code_issues
    print(f"Found {len(code_issues)} code issues.")
    return state