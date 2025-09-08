from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field

# --- Pydantic Models for Structured Output ---

class FileContent(BaseModel):
    filename: str
    content: str

class CodeIssue(BaseModel):
    file: str
    line: Optional[int] = None
    severity: str # e.g., "error", "warning", "info"
    description: str
    suggestion: Optional[str] = None # Agent 5 will fill this

class DirectoryFinding(BaseModel):
    path: str
    type: str # e.g., "sensitive_file", "bad_structure", "config_error"
    description: str
    suggestion: Optional[str] = None # Agent 5 will fill this

class AuditReport(BaseModel):
    health_score: Optional[int] = None # 0-100
    summary_bullet_points: List[str] = Field(default_factory=list)
    detailed_issues: List[Any] = Field(default_factory=list) # Can be CodeIssue or DirectoryFinding
    suggested_fixes: List[str] = Field(default_factory=list)
    final_report_text: Optional[str] = None # The compiled human-readable report

# --- LangGraph State ---
class AgentState(BaseModel):
    repo_url: str
    auth_details: Dict[str, str] # e.g., {"type": "token", "value": "ghp_..."}

    # Agent 1 Output
    extracted_files: Optional[List[FileContent]] = None

    # Agent 2 Output
    code_issues: Optional[List[CodeIssue]] = None

    # Agent 3 Output
    directory_findings: Optional[List[DirectoryFinding]] = None

    # Agent 4 Output
    audit_report: Optional[AuditReport] = AuditReport() # Initialize to avoid NoneType errors