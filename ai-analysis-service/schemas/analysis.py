"""
Analysis Schemas
---------------
Pydantic models for AI analysis requests and responses.
"""

from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime


class LogEntry(BaseModel):
    """Single log entry for analysis"""
    id: int
    message: str
    log_level: str
    endpoint: Optional[str] = None
    created_at: str
    stack_trace: Optional[str] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "id": 1,
                "message": "Database connection timeout",
                "log_level": "ERROR",
                "endpoint": "/api/checkout",
                "created_at": "2026-04-27T10:00:00",
                "stack_trace": "Traceback (most recent call last)..."
            }
        }


class AnalysisRequest(BaseModel):
    """Request to analyze an incident"""
    incident_id: int = Field(..., description="Unique incident identifier")
    incident_title: str = Field(..., description="Incident title/summary")
    incident_description: Optional[str] = Field(None, description="Detailed incident description")
    logs: List[LogEntry] = Field(..., description="Error logs to analyze")
    
    class Config:
        json_schema_extra = {
            "example": {
                "incident_id": 1,
                "incident_title": "High error rate on /api/checkout endpoint",
                "incident_description": "Detected 25 errors in 2 minutes",
                "logs": [
                    {
                        "id": 1,
                        "message": "Database connection timeout",
                        "log_level": "ERROR",
                        "endpoint": "/api/checkout",
                        "created_at": "2026-04-27T10:00:00"
                    }
                ]
            }
        }


class AnalysisResponse(BaseModel):
    """AI analysis result"""
    incident_id: int = Field(..., description="Analyzed incident ID")
    summary: str = Field(..., description="Brief summary of the issue")
    root_cause: str = Field(..., description="Identified root cause")
    suggested_fix: str = Field(..., description="Recommended fix steps")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence score (0-1)")
    analyzed_at: str = Field(..., description="Analysis timestamp")
    model_used: str = Field(default="mock", description="AI model used")
    
    class Config:
        json_schema_extra = {
            "example": {
                "incident_id": 1,
                "summary": "Database connection pool exhaustion causing checkout failures",
                "root_cause": "Connection pool limit reached due to high traffic and slow queries",
                "suggested_fix": "1. Increase connection pool size to 50\n2. Add connection timeout settings\n3. Optimize slow database queries\n4. Implement circuit breaker pattern",
                "confidence": 0.85,
                "analyzed_at": "2026-04-27T10:05:00",
                "model_used": "mock"
            }
        }


class HealthResponse(BaseModel):
    """Health check response"""
    status: str = Field(default="healthy")
    service: str = Field(default="ai-analysis-service")
    timestamp: str
    ai_model: str
    
    class Config:
        json_schema_extra = {
            "example": {
                "status": "healthy",
                "service": "ai-analysis-service",
                "timestamp": "2026-04-27T10:00:00",
                "ai_model": "mock"
            }
        }
