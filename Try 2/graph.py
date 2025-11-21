import json
from typing import Dict, Any, List
from langgraph.graph import StateGraph, END
from agents import AuditorAgents
from tools import fetch_repository_files
from utils import write_report_to_file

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
        files: List[Dict[str, Any]] = []
        syntax_issues: List[Dict[str, Any]] = []
        directory_issues: List[Dict[str, Any]] = []
        health_score: int = 0
        summary_of_issues: List[str] = []
        repo_summary: str = ""
        code_errors: List[str] = []
        improvement_suggestions: List[str] = []
        final_report: str = ""
        report_path: str = "repo_audit_report.txt"

    @staticmethod
    def _coerce_json(value: Any) -> Any:
        if isinstance(value, (dict, list)):
            return value
        if isinstance(value, str):
            try:
                return json.loads(value)
            except json.JSONDecodeError:
                return value
        return value

    def run_repository_access(self, state: AgentState) -> AgentState:
        print("---AGENT 1: Repository Access & File Extractor---")
        agent = self.auditor_agents.repository_access_agent()
        result = agent.invoke({
            "input": f"Access the GitHub repository at {state['repo_url']} using the provided token.",
            "repo_url": state["repo_url"],
            "github_token": state["github_token"]
        })
        output = self._coerce_json(result.get("output"))

        if isinstance(output, list) and output and isinstance(output[0], dict) and "content" in output[0]:
            state["files"] = output
        else:
            print("Falling back to direct repository fetch...")
            state["files"] = fetch_repository_files(state["repo_url"], state["github_token"])
        return state

    def run_syntax_validation(self, state: AgentState) -> AgentState:
        print("---AGENT 2: Syntax & Code Validator---")
        agent = self.auditor_agents.syntax_validator_agent()
        chunks = state.get("files", [])
        if not chunks:
            state["syntax_issues"] = []
            return state

        files_str = "\n".join(
            [
                f"File: {chunk['path']} (chunk {chunk['chunk_index']})\nContent:\n{chunk['content']}\n---"
                for chunk in chunks
            ]
        )
        result = agent.invoke({"input": f"Validate the following files for syntax and code quality:\n{files_str}"})
        parsed_output = self._coerce_json(result.get("output"))
        state["syntax_issues"] = parsed_output if isinstance(parsed_output, list) else [parsed_output]
        return state

    def run_directory_validation(self, state: AgentState) -> AgentState:
        print("---AGENT 3: Directory & Configuration Validator---")
        agent = self.auditor_agents.directory_validator_agent()
        chunks = state.get("files", [])
        if not chunks:
            state["directory_issues"] = []
            return state

        files_str = "\n".join(
            [
                f"File: {chunk['path']} (chunk {chunk['chunk_index']})\nContent:\n{chunk['content']}\n---"
                for chunk in chunks
            ]
        )
        result = agent.invoke(
            {
                "input": (
                    "Validate the directory structure and configuration files in the following repository files:\n"
                    f"{files_str}"
                )
            }
        )
        parsed_output = self._coerce_json(result.get("output"))
        state["directory_issues"] = parsed_output if isinstance(parsed_output, list) else [parsed_output]
        return state

    def run_summarization(self, state: AgentState) -> AgentState:
        print("---AGENT 4: Summarizer & Health Scorer---")
        agent = self.auditor_agents.summarizer_agent()
        payload = {
            "syntax_issues": state.get("syntax_issues", []),
            "directory_issues": state.get("directory_issues", []),
        }
        result = agent.invoke({"input": f"Summarize the following repository findings:\n{payload}"})
        summary_output = self._coerce_json(result.get("output")) or {}
        if not isinstance(summary_output, dict):
            summary_output = {"raw_output": summary_output}

        state["health_score"] = summary_output.get("health_score", 0)
        state["summary_of_issues"] = summary_output.get("summarized_issues", [])
        state["repo_summary"] = summary_output.get("repo_summary", "")
        state["code_errors"] = summary_output.get("code_errors", [])
        state["improvement_suggestions"] = summary_output.get("improvement_suggestions", [])
        return state

    def run_reporting(self, state: AgentState) -> AgentState:
        print("---AGENT 5: Solution & Reporting Agent---")
        agent = self.auditor_agents.reporting_agent()
        report_input = {
            "health_score": state["health_score"],
            "repo_summary": state.get("repo_summary", ""),
            "summarized_issues": state["summary_of_issues"],
            "syntax_issues": state.get("syntax_issues", []),
            "directory_issues": state.get("directory_issues", []),
            "code_errors": state.get("code_errors", []),
            "improvement_suggestions": state.get("improvement_suggestions", []),
        }
        result = agent.invoke({"input": f"Generate a final report with solutions for the following data: {report_input}"})
        final_report = result.get("output", "")
        state["final_report"] = final_report
        state["report_path"] = write_report_to_file(final_report, state.get("report_path", "repo_audit_report.txt"))
        return state