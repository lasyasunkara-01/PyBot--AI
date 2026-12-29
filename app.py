
import streamlit as st
from google import genai

# Website settings
st.set_page_config(
    page_title="PyBot AI",
    page_icon="🤖"
)

# Gemini connection
client = genai.Client(
    api_key=st.secrets["GEMINI_API_KEY"]
)

# Website heading
st.title("🤖 PyBot AI")
st.write("Your Personal AI Chatbot")

# Store chat messages
if "messages" not in st.session_state:
    st.session_state.messages = []

# Clear chat button
if st.button("Clear Chat"):
    st.session_state.messages = []
    st.rerun()

# Display old messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# User question
question = st.chat_input("Ask PyBot anything...")

if question:

    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.markdown(question)

    conversation = "\n".join(
        message["role"] + ": " + message["content"]
        for message in st.session_state.messages
    )

    with st.chat_message("assistant"):
        with st.spinner("PyBot is thinking..."):
            try:
                response = client.models.generate_content(
                    model="gemini-3.5-flash",
                    contents=conversation
                )

                answer = response.text
                st.markdown(answer)

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer
                })

            except Exception:
                st.error("Sorry, something went wrong.")
