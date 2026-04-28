"""
Repository Schemas
-----------------
Pydantic models for repository operations.
"""

from pydantic import BaseModel, Field
from typing import Optional, List


class RepositoryConnectRequest(BaseModel):
    """Request to connect to a GitHub repository"""
    repo: str = Field(..., description="Repository URL or owner/repo (e.g., 'facebook/react' or 'https://github.com/facebook/react')")
    token: Optional[str] = Field(None, description="GitHub personal access token (optional for public repos)")
    branch: Optional[str] = Field("main", description="Branch to analyze (default: main)")
    
    class Config:
        json_schema_extra = {
            "example": {
                "repo": "facebook/react",
                "token": None,
                "branch": "main"
            }
        }


class RepositoryConnectResponse(BaseModel):
    """Response after connecting to repository"""
    repo_name: str = Field(..., description="Full repository name (owner/repo)")
    status: str = Field(..., description="Connection status")
    files_processed: int = Field(..., description="Number of files processed")
    context_file: str = Field(..., description="Path to generated context file")
    message: str = Field(..., description="Status message")
    
    class Config:
        json_schema_extra = {
            "example": {
                "repo_name": "facebook/react",
                "status": "success",
                "files_processed": 45,
                "context_file": "context_storage/facebook_react_context.md",
                "message": "Repository context generated successfully"
            }
        }


class ContextListResponse(BaseModel):
    """Response with list of available contexts"""
    total: int = Field(..., description="Total number of contexts")
    contexts: List[dict] = Field(..., description="List of context metadata")
    
    class Config:
        json_schema_extra = {
            "example": {
                "total": 2,
                "contexts": [
                    {
                        "repo_name": "facebook/react",
                        "filename": "facebook_react_context.md",
                        "size": 150000,
                        "created_at": "2026-04-27T10:00:00",
                        "updated_at": "2026-04-27T10:00:00"
                    }
                ]
            }
        }


class AnalysisWithContextRequest(BaseModel):
    """Analysis request with repository context"""
    incident_id: int = Field(..., description="Incident ID")
    incident_title: str = Field(..., description="Incident title")
    incident_description: Optional[str] = Field(None, description="Incident description")
    logs: List[dict] = Field(..., description="Error logs")
    repo_name: Optional[str] = Field(None, description="Repository name to use for context (owner/repo)")
    
    class Config:
        json_schema_extra = {
            "example": {
                "incident_id": 1,
                "incident_title": "Database connection errors",
                "logs": [
                    {
                        "id": 1,
                        "message": "Connection timeout in user_service.py",
                        "log_level": "ERROR",
                        "endpoint": "/api/users",
                        "created_at": "2026-04-27T10:00:00"
                    }
                ],
                "repo_name": "mycompany/user-service"
            }
        }
