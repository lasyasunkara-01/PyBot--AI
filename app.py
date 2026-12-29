import streamlit as st
from google import genai
from datetime import datetime
from zoneinfo import ZoneInfo

# -----------------------------
# 1. PAGE CONFIGURATION
# -----------------------------

st.set_page_config(
    page_title="PyBot AI",
    page_icon="🤖",
    layout="centered"
)

# -----------------------------
# 2. GEMINI CONNECTION
# -----------------------------

try:
    api_key = st.secrets["GEMINI_API_KEY"]
    client = genai.Client(api_key=api_key)

except Exception:
    st.error("Gemini API key is missing. Please check Streamlit Secrets.")
    st.stop()

# -----------------------------
# 3. CURRENT DATE
# -----------------------------

today = datetime.now(
    ZoneInfo("Asia/Kolkata")
).strftime("%d %B %Y")

# -----------------------------
# 4. SYSTEM INSTRUCTIONS
# -----------------------------

SYSTEM_INSTRUCTION = f"""
You are PyBot AI, a helpful and intelligent AI assistant.

Today's date is {today}.
The user's timezone is Asia/Kolkata.

Your responsibilities:

1. Give accurate, useful and clear answers.
2. Understand follow-up questions using conversation history.
3. Never present outdated information as current.
4. Never invent facts, dates, names or statistics.
5. If you are unsure, clearly explain that.
6. Do not pretend to have live internet access.
7. Explain technical topics in beginner-friendly language.
8. Use simple English unless another language is requested.
9. For current events, mention when information may need verification.
10. Be polite and professional.
"""

# -----------------------------
# 5. WEBSITE HEADING
# -----------------------------

st.title("🤖 PyBot AI")

st.caption("Your Personal AI Assistant")

st.write(
    "Hello! I am PyBot. Ask me anything!"
)

st.divider()

# -----------------------------
# 6. CHAT HISTORY
# -----------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []

# -----------------------------
# 7. CLEAR CHAT BUTTON
# -----------------------------

if st.button("🗑️ Clear Chat"):
    st.session_state.messages = []
    st.rerun()

# -----------------------------
# 8. DISPLAY OLD MESSAGES
# -----------------------------

for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# -----------------------------
# 9. USER INPUT
# -----------------------------

question = st.chat_input("Ask PyBot anything...")

if question:

    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.markdown(question)

    # Build conversation history
    conversation = "\n\n".join(
        message["role"].upper() + ": " + message["content"]
        for message in st.session_state.messages
    )

    # -----------------------------
    # 10. GENERATE AI RESPONSE
    # -----------------------------

    with st.chat_message("assistant"):

        try:

            def generate_response():

                response_stream = client.models.generate_content_stream(
                    model="gemini-3.5-flash",
                    contents=(
                        SYSTEM_INSTRUCTION
                        + "\n\nConversation:\n"
                        + conversation
                    )
                )

                for chunk in response_stream:

                    if chunk.text:
                        yield chunk.text

            answer = st.write_stream(
                generate_response()
            )

            # Save AI response
            st.session_state.messages.append({
                "role": "assistant",
                "content": answer
            })

        except Exception as error:

            st.error(
                "Sorry! I could not generate a response."
            )

            st.caption(
                f"Technical details: {error}"
            )
