from typing import List, Optional, Literal
from pydantic import BaseModel, Field

Role = Literal["user", "assistant", "system"]

class Message(BaseModel):
    role: Role
    content: str

class Preference(BaseModel):
    key: str
    value: str
    confidence: float = Field(ge=0, le=1)
    evidence: List[str] = []

class EmotionPattern(BaseModel):
    pattern: str
    triggers: List[str] = []
    intensity: Optional[Literal["low", "medium", "high"]] = None
    examples: List[str] = []
    confidence: float = Field(ge=0, le=1)

class Fact(BaseModel):
    fact: str
    category: Optional[str] = None
    longevity: Optional[Literal["short", "medium", "long"]] = None
    confidence: float = Field(ge=0, le=1)
    evidence: List[str] = []

class MemoryRecord(BaseModel):
    preferences: List[Preference] = []
    emotions: List[EmotionPattern] = []
    facts: List[Fact] = []
    summary: Optional[str] = None

class SessionIn(BaseModel):
    messages: List[Message]

class ExtractRequest(BaseModel):
    messages: List[Message]
    use_llm: bool = False
    model: Optional[str] = None
    provider: Optional[Literal["openai", "groq"]] = "openai"

class ExtractResponse(BaseModel):
    memories: MemoryRecord

class PersonalityProfile(BaseModel):
    id: Literal["calm_mentor", "witty_friend", "therapist"]

class TransformRequest(BaseModel):
    base_reply: str
    personality: PersonalityProfile
    memories: Optional[MemoryRecord] = None

class TransformResponse(BaseModel):
    before: str
    after: str
    diffs: List[str] = []
