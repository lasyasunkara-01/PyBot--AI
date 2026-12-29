import streamlit as st
from google import genai

st.set_page_config(
    page_title="PyBot AI",
    page_icon="🤖"
)

client = genai.Client(
    api_key=st.secrets["GEMINI_API_KEY"]
)

st.title("🤖 PyBot AI")
st.write("Your Personal AI Chatbot")

if "messages" not in st.session_state:
    st.session_state.messages = []

if st.button("Clear Chat"):
    st.session_state.messages = []
    st.rerun()

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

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
        try:
            def generate_response():
                stream = client.models.generate_content_stream(
                    model="gemini-3.5-flash",
                    contents=conversation
                )

                for chunk in stream:
                    if chunk.text:
                        yield chunk.text

            answer = st.write_stream(generate_response())

            st.session_state.messages.append({
                "role": "assistant",
                "content": answer
            })

        except Exception as e:
            st.error(f"Something went wrong: {e}")
