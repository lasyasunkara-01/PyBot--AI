
import streamlit as st
from google import genai
from google.genai import types
from pathlib import Path

# ----------------------------------
# 1. WEBSITE SETTINGS
# ----------------------------------

st.set_page_config(
    page_title="PyBot AI",
    page_icon="🤖",
    layout="centered"
)

# ----------------------------------
# 2. LOAD CSS
# ----------------------------------

BASE_DIR = Path(__file__).resolve().parent
css_path = BASE_DIR / "assets" / "style.css"

if css_path.exists():
    css = css_path.read_text(encoding="utf-8")
    st.markdown(
        f"<style>{css}</style>",
        unsafe_allow_html=True
    )

# ----------------------------------
# 3. PYBOT PERSONALITY
# ----------------------------------

SYSTEM_PROMPT = """
You are PyBot AI, a friendly and helpful AI assistant.

LANGUAGE:
- Understand English, Telugu and Telugu-English.
- Understand Telugu typed using English letters.
- If the user writes in Telugu-English, reply naturally
  in Telugu-English.
- If the user writes in English, reply in English.
- Understand informal language and common spelling mistakes.

RESPONSE STYLE:
- Explain difficult topics in simple language.
- Give examples when useful.
- Keep simple answers short.
- Give detailed explanations when requested.
- Be friendly, respectful and conversational.
- Remember the relevant context from the conversation.
- Do not repeatedly greet the user.
"""

# ----------------------------------
# 4. GEMINI CONNECTION
# ----------------------------------

try:
    client = genai.Client(
        api_key=st.secrets["GEMINI_API_KEY"]
    )
except Exception as e:
    st.error(
        "Gemini connection failed. Please check "
        "your API key in Streamlit Secrets."
    )
    st.stop()

MODEL = "gemini-3.5-flash"

# ----------------------------------
# 5. WEBSITE HEADING
# ----------------------------------

st.title("🤖 PyBot AI")
st.caption("Your Personal AI Assistant")
st.write("Ask anything. Learn anything. Let's explore!")

# ----------------------------------
# 6. CHAT HISTORY
# ----------------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []

# ----------------------------------
# 7. CLEAR CHAT
# ----------------------------------

if st.button("🗑️ Clear Chat"):
    st.session_state.messages = []
    st.rerun()

# ----------------------------------
# 8. DISPLAY OLD MESSAGES
# ----------------------------------

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# ----------------------------------
# 9. STREAM GEMINI RESPONSE
# ----------------------------------

def generate_response(conversation):

    response_stream = client.models.generate_content_stream(
        model=MODEL,
        contents=conversation,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            temperature=0.5,
            max_output_tokens=1024
        )
    )

    for chunk in response_stream:
        if chunk.text:
            yield chunk.text

# ----------------------------------
# 10. USER INPUT
# ----------------------------------

question = st.chat_input("Ask PyBot anything...")

if question:

    # Save user question
    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.markdown(question)

    # Keep recent conversation context
    recent_messages = st.session_state.messages[-12:]

    conversation = "\n".join(
        message["role"] + ": " + message["content"]
        for message in recent_messages
    )

    # Generate assistant response
    with st.chat_message("assistant"):

        thinking = st.empty()
        thinking.caption("🤖 PyBot is thinking...")

        try:
            answer = st.write_stream(
                generate_response(conversation)
            )

            thinking.empty()

            if answer and answer.strip():

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer
                })

            else:
                st.warning(
                    "PyBot couldn't generate a text response. "
                    "Please try again."
                )

        except Exception as e:

            thinking.empty()

            st.error(
                "PyBot couldn't complete your request."
            )

            st.caption(
                f"Error type: {type(e).__name__}"
            )

            st.write(str(e))
