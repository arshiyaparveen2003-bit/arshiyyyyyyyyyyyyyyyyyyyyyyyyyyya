import json
import os
import textwrap
import requests
import streamlit as st

st.set_page_config(page_title="GuppShupp Tester", page_icon="💬", layout="wide")

st.title("GuppShupp Memory & Personality Tester")

with st.sidebar:
    st.header("Server")
    server_url = st.text_input("API Base URL", value=os.getenv("API_BASE_URL", "http://127.0.0.1:8001"))
    st.caption("Ensure FastAPI is running: uvicorn app.main:app --reload --port 8000")

    st.header("LLM Settings")
    use_llm = st.checkbox("Use LLM for extraction", value=True)
    provider = st.selectbox("Provider", options=["groq", "openai"], index=0)
    default_model = "llama-3.1-8b-instant" if provider == "groq" else "gpt-4o-mini"
    model = st.text_input("Model", value=default_model)

    st.header("Personality")
    personality = st.selectbox("Style", options=["calm_mentor", "witty_friend", "therapist"], index=0)

st.subheader("1) Messages")
def _sample_messages():
    return [
        {"role": "user", "content": "I prefer dark mode and usually work late."},
        {"role": "user", "content": "I live in Bangalore and work at a startup."},
        {"role": "user", "content": "I'm excited about the new feature but frustrated when apps crash again and again."},
    ]

col1, col2 = st.columns([3, 2])
with col1:
    messages_text = st.text_area(
        "Paste messages JSON (array of {role, content})",
        value=json.dumps(_sample_messages(), indent=2),
        height=240,
    )
with col2:
    st.markdown("""
    - Format must be: `[{"role":"user","content":"..."}, ...]`
    - Only user messages are sent to the LLM
    - You can test heuristic extraction by unchecking "Use LLM"
    """)

extract_clicked = st.button("Run Extraction")

extract_result = None
if extract_clicked:
    try:
        payload = {
            "messages": json.loads(messages_text),
            "use_llm": bool(use_llm),
            "provider": provider,
            "model": model or None,
        }
        resp = requests.post(f"{server_url}/api/extract", json=payload, timeout=60)
        if not resp.ok:
            st.error(f"Extraction failed: {resp.status_code} {resp.text}")
        else:
            extract_result = resp.json()
            st.success("Extraction completed")
    except requests.HTTPError as e:
        status = getattr(e.response, "status_code", "")
        body = getattr(e.response, "text", str(e))
        st.error(f"Extraction failed: {status} {body}")
    except Exception as e:
        st.error(f"Extraction failed: {e}")

if extract_result:
    st.subheader("Memories (Structured)")
    st.json(extract_result)

    st.subheader("2) Personality Transform")
    base_reply = st.text_area(
        "Base reply", value="Thanks for the details. Here's what we can do next.", height=120
    )
    if st.button("Transform Reply"):
        try:
            payload = {
                "base_reply": base_reply,
                "personality": {"id": personality},
                "memories": extract_result.get("memories"),
            }
            resp = requests.post(f"{server_url}/api/transform", json=payload, timeout=60)
            if not resp.ok:
                st.error(f"Transform failed: {resp.status_code} {resp.text}")
            else:
                data = resp.json()
                st.markdown("**Before:**")
                st.code(data.get("before", ""))
                st.markdown("**After:**")
                st.code(data.get("after", ""))
                if data.get("diffs"):
                    st.markdown("**Diffs:**")
                    for d in data["diffs"]:
                        st.write(f"- {d}")
        except requests.HTTPError as e:
            status = getattr(e.response, "status_code", "")
            body = getattr(e.response, "text", str(e))
            st.error(f"Transform failed: {status} {body}")
        except Exception as e:
            st.error(f"Transform failed: {e}")
