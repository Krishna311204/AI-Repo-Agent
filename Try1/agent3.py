def agent_3_directory_validator(state: AgentState) -> AgentState:
    print("---Agent 3: Directory & Configuration Validator---")
    if not state.extracted_files:
        print("No files to validate.")
        return state

    directory_findings: List[DirectoryFinding] = []
    parser = JsonOutputParser(pydantic_object=List[DirectoryFinding])

    file_names_only = [f.filename for f in state.extracted_files]
    file_contents_map = {f.filename: f.content for f in state.extracted_files}

    # --- Rule-based checks (can be augmented by LLM) ---
    sensitive_extensions = ['.env', '.pem', '.key', '.cer', '.p12', '.log', '.az', 'id_rsa']
    config_files = ['package.json', 'requirements.txt', 'pyproject.toml', 'pom.xml', 'Dockerfile', 'docker-compose.yml', '.github/workflows/']

    for filename in file_names_only:
        # Sensitive files
        if any(filename.endswith(ext) or ext in filename for ext in sensitive_extensions):
            directory_findings.append(DirectoryFinding(
                path=filename,
                type="sensitive_file",
                description=f"Potentially sensitive file exposed: {filename}"
            ))
        # Basic directory structure check (example: enforce 'src' or 'app' for main code)
        if ('.py' in filename or '.js' in filename) and not (filename.startswith(('src/', 'app/', 'lib/', 'api/')) or '/' not in filename):
             # This is a very basic heuristic, LLM is better for nuance
            pass

    # --- LLM-based validation for configuration files ---
    for config_file in config_files:
        if config_file in file_contents_map:
            prompt = ChatPromptTemplate.from_messages([
                ("system", """You are an expert on project structure and configuration file validation.
                Review the provided configuration file for best practices, missing essential fields,
                security concerns (e.g., hardcoded secrets), or any red flags.
                If issues are found, return a JSON list of DirectoryFinding objects. If no issues, return an empty list.
                {format_instructions}
                """),
                ("user", "Config File: {filename}\n\nContent:\n{content}")
            ])

            chain = prompt | llm | parser
            try:
                response = chain.invoke({
                    "filename": config_file,
                    "content": file_contents_map[config_file],
                    "format_instructions": parser.get_format_instructions()
                })
                directory_findings.extend(response)
            except Exception as e:
                print(f"Error validating config {config_file}: {e}")
                directory_findings.append(DirectoryFinding(
                    path=config_file,
                    type="config_error",
                    description=f"LLM failed to process config file: {e}"
                ))

    state.directory_findings = directory_findings
    print(f"Found {len(directory_findings)} directory and configuration findings.")
    return state