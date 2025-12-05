from __future__ import annotations
from typing import Optional
from pydantic import BaseModel, Field


class RafiqContext(BaseModel):
    """
    Contexte de conversation / utilisateur pour Rafiq-AI.
    (Optionnel, utile si tu veux le réutiliser ailleurs ou pour un endpoint JSON-only)
    """
    session_id: Optional[str] = Field(
        None,
        description="Conversation/session id to preserve memory",
    )
    user_name: str = Field(
        "mhamed",
        description="User id/name for audit/multi-user",
    )
    language: str = Field(
        "fr",
        description="Preferred language: 'fr' or 'hassaniya'",
    )
    role: Optional[str] = Field(
        None,
        description="Role of the user (visitor, admin, organizer, etc.)",
    )
    text: Optional[str] = Field(
        None,
        description="User message or extra context",
    )


class RafiqChatResponse(BaseModel):
    """
    Response model for successful Rafiq-AI chat answer.
    """
    success: bool = True
    session_id: str
    answer: str
    # For now sources is just a string; later you can change it to list[SourceChunk]
    sources: Optional[str] = None
    uploaded_file: Optional[str] = None
    language: Optional[str] = None


class RafiqChatErrorResponse(BaseModel):
    """
    Response model for failed Rafiq-AI request.
    """
    success: bool = False
    error: str
