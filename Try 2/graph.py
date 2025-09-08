from typing import Dict, Any, List
from langgraph.graph import StateGraph, END
from agents import AuditorAgents

class AuditGraph:
    def __init__(self, google_api_key: str):
        self.auditor_agents = AuditorAgents(google_api_key)
        self.workflow = StateGraph(self.AgentState)

        # Add nodes for each agent
        self.workflow.add_node("repository_access", self.run_repository_access)
        self.workflow.add_node("syntax_validation", self.run_syntax_validation)
        self.workflow.add_node("directory_validation", self.run_directory_validation)
        self.workflow.add_node("summarization", self.run_summarization)
        self.workflow.add_node("reporting", self.run_reporting)

        # Set entry point
        self.workflow.set_entry_point("repository_access")

        # Add edges for sequential flow
        self.workflow.add_edge("repository_access", "syntax_validation")
        self.workflow.add_edge("syntax_validation", "directory_validation")
        self.workflow.add_edge("directory_validation", "summarization")
        self.workflow.add_edge("summarization", "reporting")
        self.workflow.add_edge("reporting", END)

        self.app = self.workflow.compile()

    class AgentState(Dict):
        repo_url: str
        github_token: str
        files: Dict[str, str] = {}
        syntax_issues: List[Dict[str, str]] = []
        directory_issues: List[Dict[str, str]] = []
        health_score: int = 0
        summary_of_issues: List[str] = []
        final_report: str = ""

    def run_repository_access(self, state: AgentState) -> AgentState:
        print("---AGENT 1: Repository Access & File Extractor---")
        agent = self.auditor_agents.repository_access_agent()
        result = agent.invoke({
            "input": f"Access the GitHub repository at {state['repo_url']} using the provided token.",
            "repo_url": state["repo_url"],
            "github_token": state["github_token"]
        })
        state["files"] = result["output"] # Assuming the agent's output is the dict of files
        return state

    def run_syntax_validation(self, state: AgentState) -> AgentState:
        print("---AGENT 2: Syntax & Code Validator---")
        agent = self.auditor_agents.syntax_validator_agent()
        # Pass the files to the agent for validation
        files_str = "\n".join([f"File: {path}\nContent:\n{content}\n---" for path, content in state["files"].items()])
        result = agent.invoke({"input": f"Validate the following files for syntax and code quality:\n{files_str}"})
        state["syntax_issues"] = result["output"] # Assuming agent outputs structured issues
        return state

    def run_directory_validation(self, state: AgentState) -> AgentState:
        print("---AGENT 3: Directory & Configuration Validator---")
        agent = self.auditor_agents.directory_validator_agent()
        # Pass file paths and contents for directory and config validation
        files_str = "\n".join([f"File: {path}\nContent:\n{content}\n---" for path, content in state["files"].items()])
        result = agent.invoke({"input": f"Validate the directory structure and configuration files in the following repository files:\n{files_str}"})
        state["directory_issues"] = result["output"] # Assuming agent outputs structured issues
        return state

    def run_summarization(self, state: AgentState) -> AgentState:
        print("---AGENT 4: Summarizer & Health Scorer---")
        agent = self.auditor_agents.summarizer_agent()
        all_issues = {"syntax_issues": state["syntax_issues"], "directory_issues": state["directory_issues"]}
        result = agent.invoke({"input": f"Summarize the following issues and assign a health score: {all_issues}"})
        state["health_score"] = result["output"]["health_score"]
        state["summary_of_issues"] = result["output"]["summarized_issues"]
        return state

    def run_reporting(self, state: AgentState) -> AgentState:
        print("---AGENT 5: Solution & Reporting Agent---")
        agent = self.auditor_agents.reporting_agent()
        report_input = {
            "health_score": state["health_score"],
            "summarized_issues": state["summary_of_issues"]
        }
        result = agent.invoke({"input": f"Generate a final report with solutions for the following: {report_input}"})
        state["final_report"] = result["output"]
        return state