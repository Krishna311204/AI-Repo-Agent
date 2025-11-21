import os
from typing import List, Dict, Any
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate
from langchain.agents import AgentExecutor, create_react_agent
from langchain_core.messages import SystemMessage
from tools import RepositoryTools

class AuditorAgents:
    def __init__(self, google_api_key: str):
        self.llm = ChatGoogleGenerativeAI(model="gemini-pro", google_api_key=google_api_key)
        self.repository_tools = [RepositoryTools.access_github_repo]

    def _create_agent(self, name: str, system_message: str, tools: List) -> AgentExecutor:
        prompt = PromptTemplate.from_template(
            f"""You are {name}. {system_message}

            You have access to the following tools:
            {{tools}}

            Use the following format:

            Question: the input question you must answer
            Thought: you should always think about what to do
            Action: the action to take, should be one of [{{tool_names}}]
            Action Input: the input to the action
            Observation: the result of the action
            ... (this Thought/Action/Action Input/Observation can repeat N times)
            Thought: I now know the final answer
            Final Answer: the final answer to the original input question

            Begin!

            Question: {{input}}
            Thought:{{agent_scratchpad}}"""
        )
        agent = create_react_agent(self.llm, tools, prompt)
        return AgentExecutor(agent=agent, tools=tools, verbose=True, handle_parsing_errors=True)

    def repository_access_agent(self) -> AgentExecutor:
        system_message = (
            "You are Agent 1, responsible for accessing a GitHub repository and extracting its files. "
            "Your goal is to provide a structured dictionary of file names and their contents to the next agent."
        )
        return self._create_agent("Repository Access & File Extractor", system_message, self.repository_tools)

    def syntax_validator_agent(self) -> AgentExecutor:
        system_message = (
            "You are Agent 2, responsible for validating the syntax and code quality of files. "
            "You will receive a dictionary of file names and contents. "
            "Your task is to identify syntax errors, missing imports, bad coding practices, "
            "unused variables, poor formatting, and insecure code snippets. "
            "Output a summary of issues in a structured JSON format."
        )
        return self._create_agent("Syntax & Code Validator", system_message, []) # No external tools needed for this agent

    def directory_validator_agent(self) -> AgentExecutor:
        system_message = (
            "You are Agent 3, responsible for validating directory structure and configuration files. "
            "You will receive a dictionary of file names and contents. "
            "Your task is to check for good directory structure (e.g., src/, tests/, config/), "
            "detect sensitive files (.env, .az, .log, unnecessary binaries), "
            "and validate configuration files (package.json, requirements.txt, pyproject.toml). "
            "Output your findings in a structured JSON format."
        )
        return self._create_agent("Directory & Configuration Validator", system_message, []) # No external tools needed

    def summarizer_agent(self) -> AgentExecutor:
        system_message = (
            "You are Agent 4, responsible for summarizing issues and assigning a health score. "
            "You will receive summaries of issues from Agent 2 and Agent 3. "
            "Calculate a health score (0-100%) based on the number and severity of issues. "
            "Summarize the repository purpose, the most critical code errors, and actionable improvements. "
            "Output must be a JSON object with the following keys: "
            "'health_score' (int), 'repo_summary' (str), 'summarized_issues' (list of strings), "
            "'code_errors' (list of strings), and 'improvement_suggestions' (list of strings)."
        )
        return self._create_agent("Summarizer & Health Scorer", system_message, [])  # No external tools needed

    def reporting_agent(self) -> AgentExecutor:
        system_message = (
            "You are Agent 5, responsible for generating solutions and the final report. "
            "You will receive the health score and summarized issues from Agent 4. "
            "For each issue, generate practical solutions (e.g., 'Remove .env file from repo', 'Follow PEP8 formatting'). "
            "Compile a final report that includes: Repository Overview, Detailed Findings, Code Errors, "
            "Directory/Config Issues, Suggested Improvements, and the overall Health Score with rationale. "
            "Output the complete report as a well-formatted string, ready to be stored in a text file."
        )
        return self._create_agent("Solution & Reporting Agent", system_message, [])  # No external tools needed