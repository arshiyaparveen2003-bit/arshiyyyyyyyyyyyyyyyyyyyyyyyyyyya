import os
from typing import List, Optional
from pydantic import ValidationError
from .schemas import Message, MemoryRecord, Preference, EmotionPattern, Fact

_SYSTEM_PROMPT = (
    "You are an information extraction engine. Given only the USER's messages, "
    "extract: (1) user preferences, (2) emotional patterns, and (3) facts worth remembering. "
    "Return STRICT JSON matching this schema: {\n"
    "  \"preferences\": [{\"key\": string, \"value\": string, \"confidence\": number 0..1, \"evidence\": [string]}],\n"
    "  \"emotions\": [{\"pattern\": \"positive|negative\", \"triggers\": [string], \"intensity\": \"low|medium|high\", \"examples\": [string], \"confidence\": number 0..1}],\n"
    "  \"facts\": [{\"fact\": string, \"category\": string|null, \"longevity\": \"short|medium|long\"|null, \"confidence\": number 0..1, \"evidence\": [string]}],\n"
    "  \"summary\": string\n"
    "}\n"
    "Only output JSON. No commentary."
)


def _openai_chat(prompt: str, model_name: str) -> str:
    from openai import OpenAI
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY not set")
    client = OpenAI(api_key=api_key)
    resp = client.chat.completions.create(
        model=model_name,
        messages=[
            {"role": "system", "content": _SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ],
        temperature=0.2,
        response_format={"type": "json_object"},
    )
    return resp.choices[0].message.content or "{}"


def _groq_chat(prompt: str, model_name: str) -> str:
    from groq import Groq
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise RuntimeError("GROQ_API_KEY not set")
    client = Groq(api_key=api_key)
    resp = client.chat.completions.create(
        model=model_name,
        messages=[
            {"role": "system", "content": _SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ],
        temperature=0.2,
        response_format={"type": "json_object"},
    )
    return resp.choices[0].message.content or "{}"


def llm_extract_memories(
    messages: List[Message],
    model: Optional[str] = None,
    provider: Optional[str] = "openai",
) -> MemoryRecord:
    user_texts = [m.content for m in messages if m.role == "user"]
    if not user_texts:
        return MemoryRecord()

    prompt = "\n\n".join(user_texts)

    if provider == "groq":
        model_name = model or "llama-3.1-8b-instant"
        content = _groq_chat(prompt, model_name)
    else:
        model_name = model or "gpt-4o-mini"
        content = _openai_chat(prompt, model_name)

    # Parse into MemoryRecord with validation
    try:
        import json
        data = json.loads(content)
        prefs = [
            Preference(
                key=p.get("key", "preference"),
                value=p.get("value", ""),
                confidence=float(p.get("confidence", 0.5)),
                evidence=list(p.get("evidence", []))[:3],
            )
            for p in data.get("preferences", [])
        ]
        emos = [
            EmotionPattern(
                pattern=e.get("pattern", "positive"),
                triggers=list(e.get("triggers", [])),
                intensity=e.get("intensity"),
                examples=list(e.get("examples", []))[:3],
                confidence=float(e.get("confidence", 0.5)),
            )
            for e in data.get("emotions", [])
        ]
        facts = [
            Fact(
                fact=f.get("fact", ""),
                category=f.get("category"),
                longevity=f.get("longevity"),
                confidence=float(f.get("confidence", 0.5)),
                evidence=list(f.get("evidence", []))[:3],
            )
            for f in data.get("facts", [])
        ]
        summary = data.get("summary")
        return MemoryRecord(preferences=prefs, emotions=emos, facts=facts, summary=summary)
    except (ValueError, ValidationError):
        return MemoryRecord()
