"""
Pydantic schemas for LLM service
"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime


# Event schema (simplified from backend)
class EventForLLM(BaseModel):
    """Event data for LLM processing"""
    event_id: str
    event_type: str
    source_device_id: str
    timestamp: str
    location: Optional[Dict[str, Any]] = None
    confidence: float
    status: str
    raw_data: Optional[Dict[str, Any]] = None
    media: Optional[Dict[str, Any]] = None
    extra: Optional[Dict[str, Any]] = None


# Request/Response schemas
class ExplainEventRequest(BaseModel):
    """Request for event explanation"""
    event: EventForLLM
    language: str = Field(default="zh", description="Language for explanation (zh/en)")


class ExplainEventResponse(BaseModel):
    """Response with event explanation"""
    explanation: str = Field(description="Human-readable explanation of the event")
    suggestion: str = Field(description="Suggested action or handling advice")
    severity: str = Field(description="Event severity assessment")


class SummaryRequest(BaseModel):
    """Request for events summary"""
    events: List[EventForLLM]
    time_range: Dict[str, str]
    language: str = Field(default="zh", description="Language for summary (zh/en)")


class SummaryResponse(BaseModel):
    """Response with events summary"""
    summary: str = Field(description="Summary of events")
    insights: List[str] = Field(description="Key insights and management suggestions")
    statistics: Dict[str, Any] = Field(description="Statistical analysis")


class QARequest(BaseModel):
    """Request for Q&A assistant"""
    query: str = Field(description="Natural language query")
    context: Optional[Dict[str, Any]] = Field(default=None, description="Optional context")


class QAResponse(BaseModel):
    """Response from Q&A assistant"""
    answer: str = Field(description="Answer to the query")
    data: Optional[Dict[str, Any]] = Field(default=None, description="Retrieved data if applicable")
    confidence: float = Field(description="Confidence score of the answer")


# Claude client schemas
class Message(BaseModel):
    """Message for Claude API"""
    role: str = Field(description="Role: user or assistant")
    content: str = Field(description="Message content")


class ClaudeRequest(BaseModel):
    """Request to Claude API"""
    messages: List[Message]
    system: Optional[str] = None
    max_tokens: int = Field(default=1024)
    temperature: float = Field(default=0.7, ge=0.0, le=1.0)
