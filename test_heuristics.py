from app.memory.heuristics import extract_memories
from app.schemas import Message


def test_extract_memories_basic():
    messages = [
        Message(role="user", content="I prefer dark mode and I really like morning runs."),
        Message(role="user", content="I'm excited about this update!"),
        Message(role="user", content="I live in Bangalore and I work at a startup."),
        Message(role="assistant", content="Noted."),
    ]
    mem = extract_memories(messages)
    assert mem.preferences
    assert any(e.pattern == "positive" for e in mem.emotions)
    assert mem.facts
    assert mem.summary
