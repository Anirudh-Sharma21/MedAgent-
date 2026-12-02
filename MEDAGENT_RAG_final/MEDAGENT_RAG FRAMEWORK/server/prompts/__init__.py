"""
Prompts package for MedAgent RAG
"""
from .transcription_prompt import (
    SYSTEM_INSTRUCTION,
    EXTRACTION_USER_PROMPT_TEMPLATE,
    build_transcription_prompt,
)

__all__ = [
    "SYSTEM_INSTRUCTION",
    "EXTRACTION_USER_PROMPT_TEMPLATE",
    "build_transcription_prompt",
]
